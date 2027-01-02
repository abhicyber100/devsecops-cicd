
import json
from datetime import datetime, timezone
from pathlib import Path

from fickling.analysis import check_safety, Severity
from fickling.fickle import Pickled
from fickling.pytorch import PyTorchModelWrapper

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
REPORT_DIR = ROOT / "reports" / "fickling"

SUPPORTED_EXTENSIONS = {
    ".pkl", ".pickle", ".pt", ".pth", ".bin"
}


def scan_file(file_path, index):
    native_report = REPORT_DIR / f"artifact-{index}.json"
    native_report.unlink(missing_ok=True)

    try:
        if file_path.suffix.lower() in {".pt", ".pth"}:
            pickled = PyTorchModelWrapper(file_path).pickled
        else:
            with file_path.open("rb") as file:
                pickled = Pickled.load(
                    file,
                    fail_on_decode_error=False,
                )

        analysis = check_safety(
            pickled,
            json_output_path=str(native_report),
        )

        severity = analysis.severity

        if severity == Severity.LIKELY_SAFE:
            status = "NO_ISSUES_REPORTED"
        else:
            status = "POTENTIALLY_UNSAFE"

        native_data = (
            json.loads(native_report.read_text(encoding="utf-8"))
            if native_report.exists()
            else None
        )

        return {
            "file": str(file_path.relative_to(ROOT)),
            "status": status,
            "severity": str(severity),
            "native_report": (
                str(native_report.relative_to(ROOT))
                if native_report.exists()
                else None
            ),
            "analysis": native_data,
        }

    except Exception as error:
        return {
            "file": str(file_path.relative_to(ROOT)),
            "status": "SCAN_ERROR",
            "error": f"{type(error).__name__}: {error}",
        }


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    artifacts = sorted(
        file
        for file in MODEL_DIR.rglob("*")
        if file.is_file()
        and file.suffix.lower() in SUPPORTED_EXTENSIONS
    ) if MODEL_DIR.exists() else []

    results = []

    print("=" * 65)
    print("Fickling AI Supply-Chain Security Assessment")
    print("=" * 65)
    print("Fickling version: 0.1.13")
    print(f"Artifacts discovered: {len(artifacts)}")

    for index, artifact in enumerate(artifacts, start=1):
        print(f"\nScanning: {artifact.relative_to(ROOT)}")

        result = scan_file(artifact, index)
        results.append(result)

        print(f"Result: {result['status']}")

        if result.get("severity"):
            print(f"Severity: {result['severity']}")

        if result.get("error"):
            print(f"Error: {result['error']}")

    unsafe_count = sum(
        item["status"] == "POTENTIALLY_UNSAFE"
        for item in results
    )

    error_count = sum(
        item["status"] == "SCAN_ERROR"
        for item in results
    )

    report = {
        "metadata": {
            "tool": "Fickling",
            "version": "0.1.13",
            "assessment": "Static pickle security analysis",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "model_directory": str(MODEL_DIR.relative_to(ROOT)),
            "supported_extensions": sorted(SUPPORTED_EXTENSIONS),
            "artifacts_found": len(artifacts),
            "artifacts_scanned": len(results),
            "potentially_unsafe_artifacts": unsafe_count,
            "scan_errors": error_count,
        },
        "status": (
            "NO_SUPPORTED_ARTIFACTS"
            if not artifacts
            else "COMPLETED"
        ),
        "results": results,
    }

    report_path = REPORT_DIR / "fickling-report.json"

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("Assessment completed")
    print("=" * 65)
    print(f"Artifacts discovered: {len(artifacts)}")
    print(f"Artifacts scanned: {len(results)}")
    print(f"Potentially unsafe artifacts: {unsafe_count}")
    print(f"Scan errors: {error_count}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
