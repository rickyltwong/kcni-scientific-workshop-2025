#!/usr/bin/env python3
"""
convert_scan.py - DICOM to NIfTI converter with metadata extraction and validation.

Runs dcm2niix on input DICOMs, parses the JSON sidecar for metadata,
validates the conversion, and generates a summary report.
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from glob import glob


def run_dcm2niix(input_dir: str, output_dir: str, scan_label: str) -> int:
    """Run dcm2niix on the input directory."""
    cmd = [
        "dcm2niix",
        "-b",
        "y",  # generate BIDS sidecar JSON
        "-ba",
        "y",  # anonymize BIDS
        "-z",
        "y",  # compress output (.nii.gz)
        "-f",
        scan_label,  # output filename pattern
        "-o",
        output_dir,
        input_dir,
    ]
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    return result.returncode


def find_output_files(output_dir: str) -> dict:
    """Find generated NIfTI and JSON files."""
    nifti_files = glob(os.path.join(output_dir, "*.nii.gz"))
    json_files = glob(os.path.join(output_dir, "*.json"))
    # Exclude our own report from the json files
    json_files = [f for f in json_files if not f.endswith("conversion_report.json")]
    return {"nifti": nifti_files, "json": json_files}


def parse_sidecar(json_path: str) -> dict:
    """Parse dcm2niix JSON sidecar and extract key metadata."""
    with open(json_path, "r") as f:
        data = json.load(f)

    # Extract commonly useful metadata fields
    metadata = {}
    fields_of_interest = [
        "Modality",
        "Manufacturer",
        "ManufacturersModelName",
        "MagneticFieldStrength",
        "RepetitionTime",
        "EchoTime",
        "FlipAngle",
        "SliceThickness",
        "SpacingBetweenSlices",
        "AcquisitionMatrix",
        "ImageOrientationPatientDICOM",
        "SeriesDescription",
        "ProtocolName",
        "SequenceName",
        "PulseSequenceType",
        "PhaseEncodingDirection",
        "TotalReadoutTime",
    ]

    for field in fields_of_interest:
        if field in data:
            metadata[field] = data[field]

    return metadata


def validate_conversion(output_files: dict) -> dict:
    """Validate that conversion produced expected files."""
    validation = {
        "nifti_count": len(output_files["nifti"]),
        "json_count": len(output_files["json"]),
        "nifti_files": [os.path.basename(f) for f in output_files["nifti"]],
        "json_files": [os.path.basename(f) for f in output_files["json"]],
        "has_nifti": len(output_files["nifti"]) > 0,
        "has_json": len(output_files["json"]) > 0,
        "status": "PASS"
        if (len(output_files["nifti"]) > 0 and len(output_files["json"]) > 0)
        else "FAIL",
    }

    # Add file sizes
    validation["nifti_sizes_bytes"] = {
        os.path.basename(f): os.path.getsize(f) for f in output_files["nifti"]
    }

    return validation


def generate_report(
    scan_label: str, dcm2niix_exit_code: int, output_files: dict, output_dir: str
) -> dict:
    """Generate the conversion report."""
    validation = validate_conversion(output_files)

    # Parse metadata from first JSON sidecar if available
    metadata = {}
    if output_files["json"]:
        try:
            metadata = parse_sidecar(output_files["json"][0])
        except Exception as e:
            metadata = {"error": str(e)}

    report = {
        "scan_label": scan_label,
        "timestamp": datetime.now().isoformat(),
        "dcm2niix_exit_code": dcm2niix_exit_code,
        "validation": validation,
        "metadata": metadata,
        "overall_status": "SUCCESS"
        if (dcm2niix_exit_code == 0 and validation["status"] == "PASS")
        else "FAILURE",
    }

    # Write report to output directory
    report_path = os.path.join(output_dir, "conversion_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nConversion report written to: {report_path}")
    print(f"Overall status: {report['overall_status']}")

    return report


def main():
    parser = argparse.ArgumentParser(
        description="Convert DICOM to NIfTI with metadata extraction and validation"
    )
    parser.add_argument(
        "-i", "--input", required=True, help="Input directory containing DICOM files"
    )
    parser.add_argument(
        "-o", "--output", required=True, help="Output directory for NIfTI files"
    )
    parser.add_argument(
        "-l",
        "--label",
        default="scan",
        help="Scan label for output filename (default: scan)",
    )

    args = parser.parse_args()

    # Ensure output directory exists
    os.makedirs(args.output, exist_ok=True)

    print("=== DICOM to NIfTI Conversion ===")
    print(f"Input:  {args.input}")
    print(f"Output: {args.output}")
    print(f"Label:  {args.label}")
    print()

    # Run dcm2niix
    exit_code = run_dcm2niix(args.input, args.output, args.label)

    # Find output files
    output_files = find_output_files(args.output)

    # Generate report
    report = generate_report(args.label, exit_code, output_files, args.output)

    # Exit with appropriate code
    sys.exit(0 if report["overall_status"] == "SUCCESS" else 1)


if __name__ == "__main__":
    main()
