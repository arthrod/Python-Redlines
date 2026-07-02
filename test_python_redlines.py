#!/usr/bin/env python3

import os
import sys
import time
import platform
from pathlib import Path

# Add the src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from python_redlines.engines import XmlPowerToolsEngine

def test_python_redlines():
    # Get the docx files
    doc_a_path = "forredlinetest_a.docx"
    doc_b_path = "forredlinetest_b.docx"
    output_path = "python_redlines_output.docx"

    print("=" * 60)
    print("Testing Python-Redlines package")
    print("=" * 60)

    # Check file sizes
    size_a = os.path.getsize(doc_a_path)
    size_b = os.path.getsize(doc_b_path)
    print(f"\nInput files:")
    print(f"  Document A: {size_a:,} bytes")
    print(f"  Document B: {size_b:,} bytes")

    # Check platform
    system = platform.system()
    arch = platform.machine()
    print(f"\nPlatform: {system} {arch}")

    # Initialize the engine
    print("\nInitializing XmlPowerToolsEngine...")
    try:
        engine = XmlPowerToolsEngine()
        print("  Engine initialized successfully")
    except Exception as e:
        print(f"  Error initializing engine: {e}")
        print("  Note: This tool requires .NET 8 runtime to be installed")
        return

    # Perform redline comparison
    print("\nPerforming redline comparison...")
    start_time = time.time()

    try:
        # Read the files
        with open(doc_a_path, 'rb') as f:
            doc_a_bytes = f.read()
        with open(doc_b_path, 'rb') as f:
            doc_b_bytes = f.read()

        # Run the comparison
        result, stdout, stderr = engine.run_redline(
            author_tag="Python-Redlines Test",
            original=doc_a_bytes,
            modified=doc_b_bytes
        )

        # Save the result
        with open(output_path, 'wb') as f:
            f.write(result)

        end_time = time.time()
        processing_time = end_time - start_time

        print(f"  Processing time: {processing_time:.3f} seconds")
        print(f"  Success! Redlined document saved to: {output_path}")

        output_size = os.path.getsize(output_path)
        print(f"  Output file size: {output_size:,} bytes")

    except FileNotFoundError as e:
        print(f"  Error: Binary not found - {e}")
        print("  The C# binary may not be available for this platform")
        return
    except Exception as e:
        print(f"  Error during comparison: {e}")
        return

    # Analysis
    print("\n" + "=" * 60)
    print("ANALYSIS - Python-Redlines package")
    print("=" * 60)

    print("\n1. SIZE:")
    print(f"   - Package includes C# binaries for multiple platforms")
    print(f"   - Requires .NET 8 runtime (~200MB)")
    print(f"   - Binary distribution size varies by platform")

    print("\n2. EASE OF INTEGRATION INTO PYTHON:")
    print(f"   - Good - Python wrapper for C# utility")
    print(f"   - Requires .NET 8 runtime installation")
    print(f"   - API: XmlPowerToolsEngine().run_redline()")
    print(f"   - Currently not on PyPI (install from GitHub)")

    print("\n3. SPEED:")
    print(f"   - Processing time: {processing_time:.3f} seconds")
    print(f"   - Includes full DOCX processing and formatting")
    print(f"   - Slower than text-only but preserves document structure")

    print("\n4. NATIVE COMPATIBILITY WITH OTHER FORMATS:")
    print(f"   - Input: Native DOCX support (preserves all formatting)")
    print(f"   - Output: DOCX with tracked changes")
    print(f"   - Preserves styles, formatting, images, tables, etc.")
    print(f"   - True document-level comparison (not just text)")
    print(f"   - Based on Open-XML-PowerTools (mature library)")

if __name__ == "__main__":
    test_python_redlines()