#!/usr/bin/env python3
"""
Rebuild V3.1.1 package: compute manifests, create ZIP, generate sidecar.
"""
import hashlib
import json
import os
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(r"D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_1_2026-12-31")
ZIP_NAME = "F03_V3_1_1_FINAL_RECONCILED.zip"
SIDECAR_NAME = "F03_V3_1_1_FINAL_RECONCILED.zip.sha256"
SHA256_MANIFEST_NAME = "SHA256_MANIFEST.json"
ZIP_MANIFEST_NAME = "ZIP_MANIFEST.json"

# Files to exclude from payload (these are at root level)
ROOT_EXCLUDES = {ZIP_NAME, SIDECAR_NAME, SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME, "rebuild_package.py", "F03_V3_1_1_PUBLICATION_REPORT.md"}

# Text file extensions that get newline normalization
TEXT_EXTS = {'.py', '.md', '.json', '.csv', '.xml', '.ps1', '.patch', '.diff', '.ini', '.sha256', '.txt'}

def normalize_content(content: bytes, ext: str) -> bytes:
    """Normalize text files to LF-only, no BOM."""
    if ext.lower() not in TEXT_EXTS:
        return content
    # Decode as UTF-8, normalize newlines, remove BOM
    try:
        text = content.decode('utf-8-sig')  # removes BOM
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        return text.encode('utf-8')
    except UnicodeDecodeError:
        # Not valid UTF-8, treat as binary
        return content

def compute_file_hash(filepath: Path) -> Tuple[str, int, bool]:
    """Compute SHA-256 of file (normalized for text files). Returns (hash, size, is_binary)."""
    ext = filepath.suffix
    content = filepath.read_bytes()
    normalized = normalize_content(content, ext)
    is_binary = ext.lower() not in TEXT_EXTS or normalized != content
    sha256 = hashlib.sha256(normalized).hexdigest()
    return sha256, len(normalized), is_binary

def collect_payload_files(root: Path) -> List[Path]:
    """Collect all payload files (recursive, excluding root-level manifests/ZIP/sidecar)."""
    files = []
    for path in root.rglob('*'):
        if path.is_file():
            # Skip root-level excludes
            if path.parent == root and path.name in ROOT_EXCLUDES:
                continue
            # Skip any .git directories
            if '.git' in path.parts:
                continue
            files.append(path)
    return sorted(files, key=lambda p: str(p.relative_to(root)).replace('\\', '/'))

def create_zip_with_manifests(zip_path: Path, payload_files: List[Path], root: Path, include_zip_manifest: bool = True):
    """Create ZIP with payload files and manifests."""
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        # Add payload files
        for fpath in payload_files:
            rel_path = str(fpath.relative_to(root)).replace('\\', '/')
            ext = fpath.suffix
            content = fpath.read_bytes()
            normalized = normalize_content(content, ext)
            zf.writestr(rel_path, normalized)
        
        # Add SHA256_MANIFEST
        manifest_path = root / SHA256_MANIFEST_NAME
        content = manifest_path.read_bytes()
        normalized = normalize_content(content, '.json')
        zf.writestr(SHA256_MANIFEST_NAME, normalized)
        
        # Add ZIP_MANIFEST if requested
        if include_zip_manifest:
            manifest_path = root / ZIP_MANIFEST_NAME
            content = manifest_path.read_bytes()
            normalized = normalize_content(content, '.json')
            zf.writestr(ZIP_MANIFEST_NAME, normalized)

def compute_zip_manifest(zip_path: Path) -> Tuple[List[Dict], int]:
    """Compute ZIP manifest entries from ZIP file. Returns (entries, payload_count)."""
    entries = []
    payload_count = 0
    with zipfile.ZipFile(zip_path, 'r') as zf:
        for info in zf.infolist():
            entry_bytes = zf.read(info.filename)
            entry_sha256 = hashlib.sha256(entry_bytes).hexdigest()
            # Normalize path to forward slashes
            norm_path = info.filename.replace('\\', '/')
            is_manifest = norm_path in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME)
            if not is_manifest:
                payload_count += 1
            entries.append({
                "path": norm_path,
                "sha256": entry_sha256,
                "size": info.file_size,
                "crc32": f"{info.CRC:08x}"
            })
    return entries, payload_count

def main():
    print(f"Root: {ROOT}")
    print(f"Collecting payload files...")
    
    payload_files = collect_payload_files(ROOT)
    print(f"Found {len(payload_files)} payload files")
    
    # Compute hashes for all payload files
    print("Computing SHA-256 hashes...")
    file_records = {}
    text_normalized = 0
    binary_count = 0
    
    for fpath in payload_files:
        rel_path = str(fpath.relative_to(ROOT)).replace('\\', '/')
        sha256, size, is_binary = compute_file_hash(fpath)
        ext = fpath.suffix
        normalized = ext.lower() in TEXT_EXTS
        if normalized and not is_binary:
            text_normalized += 1
        else:
            binary_count += 1
        file_records[rel_path] = {
            "sha256": sha256,
            "size": size,
            "normalized": normalized and not is_binary,
            "binary": is_binary
        }
    
    # Generate SHA256_MANIFEST.json
    sha256_manifest = {
        "package": "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_1_2026-12-31",
        "newline_policy": "LF only, no UTF-8 BOM, no CRLF, applied to all text files before hashing",
        "hash_algorithm": "SHA-256",
        "total_files": len(payload_files),
        "text_files_normalized": text_normalized,
        "binary_files_skipped_normalization": binary_count,
        "note": "Hashes computed on normalized content. Binary files (.zip) hashed as-is. SHA256_MANIFEST.json and ZIP_MANIFEST.json are EXCLUDED from this inventory (they are physically present in the ZIP but not self-hashed).",
        "excluded_manifests": ["SHA256_MANIFEST.json", "ZIP_MANIFEST.json"],
        "files": file_records
    }
    
    sha256_manifest_path = ROOT / SHA256_MANIFEST_NAME
    with open(sha256_manifest_path, 'w', encoding='utf-8') as f:
        json.dump(sha256_manifest, f, indent=2, ensure_ascii=False)
    print(f"Wrote {sha256_manifest_path}")
    
    # Create preliminary ZIP (with SHA256_MANIFEST only) to generate ZIP_MANIFEST entries
    zip_path = ROOT / ZIP_NAME
    print(f"\nCreating preliminary ZIP: {zip_path}")
    create_zip_with_manifests(zip_path, payload_files, ROOT, include_zip_manifest=False)
    
    # Generate ZIP_MANIFEST.json entries from preliminary ZIP
    print("Generating ZIP_MANIFEST.json entries from preliminary ZIP...")
    zip_entries, payload_entry_count = compute_zip_manifest(zip_path)
    
    # The final ZIP will have payload_entry_count + 2 (both manifests)
    total_entry_count = payload_entry_count + 2  # SHA256_MANIFEST + ZIP_MANIFEST
    excluded_manifest_count = 2
    
    zip_manifest = {
        "package": "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_1_2026-12-31",
        "zip_name": ZIP_NAME,
        "hash_algorithm": "SHA-256",
        "compression": "deflate (level 9)",
        "entry_count": total_entry_count,
        "payload_entry_count": payload_entry_count,
        "excluded_manifest_count": excluded_manifest_count,
        "excluded_manifests": ["SHA256_MANIFEST.json", "ZIP_MANIFEST.json"],
        "note": "ZIP entry SHA-256 computed on exact entry bytes. SHA256_MANIFEST.json and ZIP_MANIFEST.json are physically present in the ZIP but EXCLUDED from this inventory (cannot self-hash without circular dependency). ZIP-level SHA-256 and size are in sidecar. Total ZIP members = payload + excluded manifests.",
        "entries": zip_entries
    }
    
    zip_manifest_path = ROOT / ZIP_MANIFEST_NAME
    with open(zip_manifest_path, 'w', encoding='utf-8') as f:
        json.dump(zip_manifest, f, indent=2, ensure_ascii=False)
    print(f"Wrote {zip_manifest_path}")
    
    # Create final ZIP with both manifests
    print(f"\nCreating final ZIP with both manifests...")
    create_zip_with_manifests(zip_path, payload_files, ROOT, include_zip_manifest=True)
    
    # Compute final ZIP hash and size
    zip_bytes = zip_path.read_bytes()
    zip_sha256 = hashlib.sha256(zip_bytes).hexdigest()
    zip_size = len(zip_bytes)
    print(f"Final ZIP SHA-256: {zip_sha256}")
    print(f"Final ZIP size: {zip_size} bytes")
    
    # Write sidecar
    sidecar_path = ROOT / SIDECAR_NAME
    with open(sidecar_path, 'w') as f:
        f.write(f"{zip_sha256}  {ZIP_NAME}\n")
    print(f"Wrote sidecar: {sidecar_path}")
    
    # Verify manifests match
    print("\nVerifying manifest payload path sets...")
    sha256_paths = set(sha256_manifest["files"].keys())
    zip_payload_paths = set(e["path"] for e in zip_entries if e["path"] not in (SHA256_MANIFEST_NAME, ZIP_MANIFEST_NAME))
    print(f"SHA256 manifest paths: {len(sha256_paths)}")
    print(f"ZIP manifest payload paths: {len(zip_payload_paths)}")
    print(f"Sets equal: {sha256_paths == zip_payload_paths}")
    if sha256_paths != zip_payload_paths:
        print(f"  Only in SHA256: {sha256_paths - zip_payload_paths}")
        print(f"  Only in ZIP: {zip_payload_paths - sha256_paths}")
    
    # Verify final ZIP integrity
    print("\nVerifying final ZIP integrity...")
    with zipfile.ZipFile(zip_path, 'r') as zf:
        bad = zf.testzip()
        if bad:
            print(f"WARNING: Corrupt entry: {bad}")
        else:
            print("ZIP CRC check: PASS")
        final_entry_count = len(zf.infolist())
        print(f"Total entries in final ZIP: {final_entry_count}")
    
    print("\n=== SUMMARY ===")
    print(f"Payload files: {len(payload_files)}")
    print(f"ZIP payload entries: {payload_entry_count}")
    print(f"ZIP total entries (final): {final_entry_count}")
    print(f"ZIP SHA-256: {zip_sha256}")
    print(f"ZIP size: {zip_size} bytes")
    print(f"Sidecar: {SIDECAR_NAME}")
    print(f"ZIP_MANIFEST entry_count: {total_entry_count}")
    print(f"ZIP_MANIFEST payload_entry_count: {payload_entry_count}")
    print(f"ZIP_MANIFEST excluded_manifest_count: {excluded_manifest_count}")

if __name__ == "__main__":
    main()