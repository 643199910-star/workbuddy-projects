"""Aholo Lux3D OUS uploader.

Usage:
    python ous_upload.py <local-file> --descriptor-stdin

Descriptor JSON is read from stdin:
    {"region":"cn","descriptor":{"ousToken":"...","globalDomain":"https://...","blockSize":5242880}}

Prints a single JSON line on success:
    {"url":"https://...","md5":"...","size":123,"status":5}
"""
import argparse
import hashlib
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request

HEADER_NAME = "ous-token-v2"


def build_multipart(fields, files):
    """fields: list[(name,value)] files: list[(name,filename,bytes,content_type)]"""
    boundary = "----OUSBoundary" + hashlib.md5(os.urandom(16)).hexdigest()
    crlf = b"\r\n"
    body = bytearray()
    for name, value in fields:
        body += b"--" + boundary.encode() + crlf
        body += ('Content-Disposition: form-data; name="%s"' % name).encode() + crlf + crlf
        body += str(value).encode() + crlf
    for name, filename, data, ctype in files:
        body += b"--" + boundary.encode() + crlf
        body += (
            'Content-Disposition: form-data; name="%s"; filename="%s"' % (name, filename)
        ).encode() + crlf
        body += ("Content-Type: %s" % ctype).encode() + crlf + crlf
        body += data + crlf
    body += b"--" + boundary.encode() + b"--" + crlf
    return bytes(body), "multipart/form-data; boundary=" + boundary


def request(url, token, fields=None, files=None, method="POST", timeout=30):
    data = None
    headers = {HEADER_NAME: token, "Accept": "application/json"}
    if files is not None or fields is not None:
        data, ctype = build_multipart(fields or [], files or [])
        headers["Content-Type"] = ctype
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return json.loads(raw.decode("utf-8", "replace"))


def unwrap(payload):
    """Normalise the OUS business envelope -> data object (raises on failure)."""
    if not isinstance(payload, dict):
        return payload
    if "c" in payload:
        code = payload.get("c")
        if str(code) != "0":
            raise RuntimeError("OUS business error c=%s m=%s" % (code, payload.get("m")))
        data = payload.get("d")
        return data if isinstance(data, dict) else payload
    return payload


def poll_status(base, token, timeout=120, interval=1.0):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            payload = request(base.rstrip("/") + "/ous/api/v2/upload/status", token,
                              method="GET", timeout=30)
            data = unwrap(payload)
            status = data.get("status")
            last = data
            if status == 5:
                return data
            if status in (6, 8):
                raise RuntimeError("upload failed status=%s data=%s" % (status, json.dumps(data)[:500]))
        except urllib.error.HTTPError as exc:
            raise RuntimeError("status HTTP %s: %s" % (exc.code, exc.read()[:300]))
        time.sleep(interval)
    raise RuntimeError("upload status timeout, last=%s" % json.dumps(last)[:500])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--region", default="cn")
    ap.add_argument("--descriptor-stdin", action="store_true")
    args = ap.parse_args()

    if not args.descriptor_stdin:
        raise SystemExit("--descriptor-stdin is required")

    envelope = json.loads(sys.stdin.read())
    region = envelope.get("region", args.region)
    if region != args.region:
        raise SystemExit("region mismatch: %s != %s" % (region, args.region))
    desc = envelope["descriptor"]
    token = desc["ousToken"]
    base = desc["globalDomain"]
    block_size = int(desc["blockSize"])

    if not base.startswith("https://"):
        raise SystemExit("globalDomain must be https")

    path = os.path.abspath(args.path)
    with open(path, "rb") as fh:
        blob = fh.read()
    size = len(blob)
    md5 = hashlib.md5(blob).hexdigest()
    filename = os.path.basename(path)
    ctype = mimetypes.guess_type(filename)[0] or "application/octet-stream"

    if size <= block_size:
        payload = request(base.rstrip("/") + "/ous/api/v2/single/upload", token,
                          fields=[("md5", md5)],
                          files=[("file", filename, blob, ctype)])
        data = unwrap(payload)
        if data.get("status") != 5:
            data = poll_status(base, token)
    else:
        blocks = (size + block_size - 1) // block_size
        payload = request(base.rstrip("/") + "/ous/api/v2/block/upload/init", token,
                          fields=[("md5", md5), ("blocks", blocks), ("size", size), ("name", filename)])
        init = unwrap(payload)
        if init.get("deduplicated"):
            data = poll_status(base, token)
        else:
            lack = init.get("lackBlocks") or init.get("lack_blocks") or ""
            indexes = []
            if isinstance(lack, str) and lack.strip():
                for chunk in lack.split(","):
                    chunk = chunk.strip()
                    if "-" in chunk:
                        a, b = chunk.split("-")[:2]
                        indexes.extend(range(int(a), int(b) + 1))
                    elif chunk:
                        indexes.append(int(chunk))
            else:
                indexes = list(range(1, blocks + 1))
            for idx in indexes:
                start = (idx - 1) * block_size
                part = blob[start:start + block_size]
                request(base.rstrip("/") + "/ous/api/v2/block/upload/part", token,
                        fields=[("block", idx)],
                        files=[("file", "%s.part%d" % (filename, idx), part, ctype)])
            data = poll_status(base, token)

    url = data.get("url")
    if not url or not url.startswith("http"):
        raise RuntimeError("upload completed without a usable url: %s" % json.dumps(data)[:500])

    print(json.dumps({"url": url, "md5": md5, "size": size, "status": data.get("status")}))


if __name__ == "__main__":
    main()
