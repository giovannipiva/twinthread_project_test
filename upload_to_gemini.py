#!/usr/bin/env python3
"""
Upload PDF files to Google Gemini File API
Saves file IDs to a JSON file for use in n8n
"""

import google.generativeai as genai
import os
import json
from pathlib import Path
import time

# === CONFIGURATION ===
GEMINI_API_KEY = "AIzaSyBs6D19h08rKKcfw3BjH4_lkJCbx2dOvgw"  # Gemini API key
PDF_FOLDER = r"C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE\Manuali e WO"
OUTPUT_FILE = "gemini_file_ids.json"

# === SETUP ===
genai.configure(api_key=GEMINI_API_KEY)

def upload_pdf_files():
    """
    Upload all PDF files from the specified folder to Gemini
    Returns a dictionary of filename -> file_id mappings
    """
    print("\n" + "="*60)
    print("📤 GEMINI FILE UPLOAD")
    print("="*60)

    # Check if folder exists
    if not os.path.exists(PDF_FOLDER):
        print(f"❌ Error: Folder not found: {PDF_FOLDER}")
        return {}

    # Get all PDF files
    pdf_files = list(Path(PDF_FOLDER).glob("*.pdf"))

    if not pdf_files:
        print(f"❌ No PDF files found in: {PDF_FOLDER}")
        return {}

    print(f"\n📁 Found {len(pdf_files)} PDF files")
    print("-" * 60)

    file_mappings = {}
    successful = 0
    failed = 0

    for pdf_file in pdf_files:
        filename = pdf_file.name
        filepath = str(pdf_file)

        print(f"\n📄 Uploading: {filename}")
        print(f"   Size: {pdf_file.stat().st_size / 1024 / 1024:.2f} MB")

        try:
            # Upload file to Gemini
            uploaded_file = genai.upload_file(
                path=filepath,
                display_name=filename
            )

            print(f"   ✅ Success!")
            print(f"   File ID: {uploaded_file.name}")
            print(f"   URI: {uploaded_file.uri}")

            file_mappings[filename] = {
                "file_id": uploaded_file.name,
                "uri": uploaded_file.uri,
                "display_name": uploaded_file.display_name,
                "mime_type": uploaded_file.mime_type,
                "size_bytes": pdf_file.stat().st_size,
                "upload_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }

            successful += 1

            # Small delay to avoid rate limiting
            time.sleep(1)

        except Exception as e:
            print(f"   ❌ Failed: {e}")
            failed += 1
            continue

    print("\n" + "="*60)
    print(f"📊 UPLOAD SUMMARY")
    print("="*60)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📁 Total: {len(pdf_files)}")

    return file_mappings


def save_file_mappings(mappings):
    """
    Save file ID mappings to JSON file
    """
    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        OUTPUT_FILE
    )

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(mappings, f, indent=2, ensure_ascii=False)

        print(f"\n💾 File IDs saved to: {output_path}")
        return True
    except Exception as e:
        print(f"\n❌ Error saving file: {e}")
        return False


def list_uploaded_files():
    """
    List all files currently uploaded to Gemini
    """
    print("\n" + "="*60)
    print("📋 CURRENTLY UPLOADED FILES")
    print("="*60)

    try:
        files = genai.list_files()

        if not files:
            print("No files found.")
            return

        for file in files:
            print(f"\n📄 {file.display_name}")
            print(f"   ID: {file.name}")
            print(f"   State: {file.state.name}")
            print(f"   Size: {file.size_bytes / 1024 / 1024:.2f} MB")

    except Exception as e:
        print(f"❌ Error listing files: {e}")


def test_query_with_files(file_mappings):
    """
    Test querying Gemini with uploaded files
    """
    if not file_mappings:
        print("\n⚠️  No files to test with")
        return

    print("\n" + "="*60)
    print("🧪 TEST QUERY")
    print("="*60)

    # Get first file for testing
    first_file_info = list(file_mappings.values())[0]
    file_id = first_file_info["file_id"]

    print(f"\nTesting with file: {first_file_info['display_name']}")
    print(f"File ID: {file_id}")

    try:
        # Get file reference
        uploaded_file = genai.get_file(name=file_id)

        # Create model
        model = genai.GenerativeModel("gemini-1.5-flash")

        # Query with file
        response = model.generate_content([
            uploaded_file,
            "What are the common causes of high temperature alarms in HVAC systems? Answer in English, be concise."
        ])

        print("\n📊 Response:")
        print("-" * 60)
        print(response.text)
        print("-" * 60)

    except Exception as e:
        print(f"\n❌ Test query failed: {e}")


def main():
    """
    Main function
    """
    print("\n🚀 Starting Gemini File Upload Script")

    # Check API key
    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        print("\n❌ ERROR: Please set your Gemini API key in the script!")
        print("   Get your key from: https://aistudio.google.com/app/apikey")
        print("   Then edit this script and replace YOUR_GEMINI_API_KEY_HERE")
        return

    # Upload files
    file_mappings = upload_pdf_files()

    if not file_mappings:
        print("\n❌ No files were uploaded successfully")
        return

    # Save mappings
    save_file_mappings(file_mappings)

    # List all uploaded files
    list_uploaded_files()

    # Test query
    test_query = input("\n🤔 Do you want to run a test query? (y/n): ").lower()
    if test_query == 'y':
        test_query_with_files(file_mappings)

    print("\n" + "="*60)
    print("✅ DONE!")
    print("="*60)
    print("\nNext steps:")
    print("1. Check gemini_file_ids.json for file IDs")
    print("2. Use these file IDs in your n8n workflow")
    print("3. Files persist on Gemini's servers (no re-upload needed)")
    print("\nNote: Uploaded files are automatically deleted after 48 hours")
    print("      Run this script again if you need to refresh them")


if __name__ == "__main__":
    main()
