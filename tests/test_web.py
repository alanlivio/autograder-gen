import yaml
import pytest
import autograder_gen as ag
from autograder_gen.version import __version__
from autograder_gen.web.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_route(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"What is AutograderGen?" in response.data
    assert b"/static/img/workflow.svg" in response.data
    svg_resp = client.get("/static/img/workflow.svg")
    assert svg_resp.status_code == 200
    assert b"<svg" in svg_resp.data


def test_docs_route(client):
    response = client.get("/docs")
    assert response.status_code == 200
    assert b"Configuration Schema Explorer" in response.data


def test_generate_route(client):
    response = client.get("/generate")
    assert response.status_code == 200
    assert b"AutograderGen" in response.data


def test_api_validate_missing_data(client):
    response = client.post("/api/validate", json={})
    assert response.status_code == 400
    assert b"No config data provided" in response.data


def test_api_export_bundle_missing_data(client):
    response = client.post("/api/export/bundle", json={})
    assert response.status_code == 400
    assert b"No config data provided" in response.data


@pytest.mark.parametrize(
    "template_name",
    ["python", "java", "matlab"],
)
def test_web_app_import_and_export_all_templates(client, template_name):
    # 1. Fetch template via web API example endpoint (launch/import at start)
    example_resp = client.get(f"/api/example/{template_name}")
    assert example_resp.status_code == 200
    example_data = example_resp.get_json()
    assert example_data["success"] is True
    config_dict = example_data["config"]

    # 2. Validate configuration
    val_resp = client.post("/api/validate", json=config_dict)
    assert val_resp.status_code == 200
    assert val_resp.get_json()["valid"] is True

    # 3. Export bundle zip
    export_resp = client.post("/api/export/bundle", json=config_dict)
    assert export_resp.status_code == 200
    assert export_resp.headers["Content-Type"] == "application/zip"
    assert export_resp.data.startswith(b"PK\x03\x04")


def test_generate_page_contains_new_fields(client):
    response = client.get("/generate")
    assert response.status_code == 200
    assert b"retrieve_student_id" not in response.data
    assert b"wrong_file_location_deduction" in response.data
    assert b'id="wrong_file_location_deduction"' in response.data
    assert b"q-wrong-file-location-deduction-input" not in response.data
    assert b"manual_review" in response.data
    assert b"strict_file_location" in response.data
    assert b"remove_use_of_java_package" in response.data


def test_web_validate_and_export_with_expected_output_script(client):
    config = {
        "version": __version__,
        "language": "python",
        "required_submission_files": ["solution.py"],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "solution.py",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output_script": "print(f'hello {STUDENT_ID}')",
                    }
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    assert val_resp.get_json()["valid"] is True

    export_resp = client.post("/api/export/bundle", json=config)
    assert export_resp.status_code == 200
    assert export_resp.headers["Content-Type"] == "application/zip"
    assert export_resp.data.startswith(b"PK\x03\x04")


def test_web_validate_and_export_with_wrong_file_location_deduction(client):
    config = {
        "version": __version__,
        "language": "python",
        "wrong_file_location_deduction": 0.5,
        "required_submission_files": ["solution.py"],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "solution.py",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output": "hello",
                    }
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    assert val_resp.get_json()["valid"] is True

    export_resp = client.post("/api/export/bundle", json=config)
    assert export_resp.status_code == 200
    assert export_resp.headers["Content-Type"] == "application/zip"
    assert export_resp.data.startswith(b"PK\x03\x04")


def test_web_validate_and_export_with_manual_review(client):
    config = {
        "version": __version__,
        "language": "python",
        "required_submission_files": ["report.pdf"],
        "questions": [
            {
                "name": "Report",
                "marking_items": [
                    {
                        "name": "Manual PDF Review",
                        "target_file": "report.pdf",
                        "total_mark": 20.0,
                        "type": "manual_review",
                    },
                    {
                        "name": "Oral Presentation",
                        "total_mark": 10.0,
                        "type": "manual_review",
                    },
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    assert val_resp.get_json()["valid"] is True

    export_resp = client.post("/api/export/bundle", json=config)
    assert export_resp.status_code == 200
    assert export_resp.headers["Content-Type"] == "application/zip"
    assert export_resp.data.startswith(b"PK\x03\x04")


def test_upload_config_with_new_fields(client):
    import io

    yaml_content = f"""version: '{__version__}'
language: python
wrong_file_location_deduction: 0.5
required_submission_files:
  - doc.pdf
questions:
  - name: Q1
    marking_items:
      - name: Review
        type: manual_review
        target_file: doc.pdf
        total_mark: 15.0
"""
    data = {"config_file": (io.BytesIO(yaml_content.encode("utf-8")), "config.yaml")}
    resp = client.post("/upload-config", data=data, content_type="multipart/form-data")
    assert resp.status_code == 200
    res_json = resp.get_json()
    assert res_json["success"] is True
    assert res_json["config"]["wrong_file_location_deduction"] == 0.5


def test_web_validate_and_export_with_strict_file_location(client):
    config = {
        "version": __version__,
        "language": "python",
        "strict_file_location": True,
        "required_submission_files": ["solution.py"],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "solution.py",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output": "hello",
                    }
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    assert val_resp.get_json()["valid"] is True

    export_resp = client.post("/api/export/bundle", json=config)
    assert export_resp.status_code == 200
    assert export_resp.headers["Content-Type"] == "application/zip"
    assert export_resp.data.startswith(b"PK\x03\x04")


def test_web_validate_and_export_with_remove_use_of_java_package(client):
    config = {
        "version": __version__,
        "language": "java",
        "remove_use_of_java_package": True,
        "required_submission_files": ["Solution.java"],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "Solution.java",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output": "hello",
                    }
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    assert val_resp.get_json()["valid"] is True

    export_resp = client.post("/api/export/bundle", json=config)
    assert export_resp.status_code == 200
    assert export_resp.headers["Content-Type"] == "application/zip"
    assert export_resp.data.startswith(b"PK\x03\x04")


def test_web_validate_rejects_strict_file_location_with_deduction(client):
    config = {
        "version": __version__,
        "language": "python",
        "strict_file_location": True,
        "wrong_file_location_deduction": 0.5,
        "required_submission_files": ["solution.py"],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "solution.py",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output": "hello",
                    }
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    data = val_resp.get_json()
    assert data["valid"] is False
    assert any(
        "wrong_file_location_deduction is only supported when strict_file_location is False" in err
        for err in data["errors"]
    )


def test_upload_config_with_strict_file_location_and_java_package(client):
    import io

    yaml_content = f"""version: '{__version__}'
language: java
strict_file_location: true
remove_use_of_java_package: true
required_submission_files:
  - Solution.java
questions:
  - name: Q1
    marking_items:
      - name: Review
        type: manual_review
        target_file: Solution.java
        total_mark: 15.0
"""
    data = {"config_file": (io.BytesIO(yaml_content.encode("utf-8")), "config.yaml")}
    resp = client.post("/upload-config", data=data, content_type="multipart/form-data")
    assert resp.status_code == 200
    res_json = resp.get_json()
    assert res_json["success"] is True
    assert res_json["config"]["strict_file_location"] is True
    assert res_json["config"]["remove_use_of_java_package"] is True


def test_web_validate_rejects_out_of_bounds_deduction(client):
    config = {
        "version": __version__,
        "language": "python",
        "wrong_file_location_deduction": 1.5,
        "required_submission_files": ["solution.py"],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "solution.py",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output": "hello",
                    }
                ],
            }
        ],
    }
    val_resp = client.post("/api/validate", json=config)
    assert val_resp.status_code == 200
    data = val_resp.get_json()
    assert data["valid"] is False
    assert any(
        "wrong_file_location_deduction must be between 0.0 and 1.0" in err for err in data["errors"]
    )


def test_default_runtime_alerts_in_pages(client):
    gen_resp = client.get("/generate")
    assert gen_resp.status_code == 200
    assert b"default-runtime-alert" in gen_resp.data
    assert b"runtimes-data" in gen_resp.data
    assert b"runtime-summary-data" in gen_resp.data
    assert b"Python 3.10" in gen_resp.data
    assert b"OpenJDK 25" in gen_resp.data
    assert b"GNU Octave" in gen_resp.data

    docs_resp = client.get("/docs")
    assert docs_resp.status_code == 200
    assert b"Default Language Runtimes on Gradescope" in docs_resp.data
    assert b"python3-dev" in docs_resp.data
    assert b"openjdk-25-jdk" in docs_resp.data
    assert b"OpenJDK 25" in docs_resp.data
    assert b"GNU Octave" in docs_resp.data
    assert b"octave" in docs_resp.data

    home_resp = client.get("/")
    assert home_resp.status_code == 200
    assert b"Default Execution Environments" in home_resp.data
    assert b"Python 3.10" in home_resp.data
    assert b"OpenJDK 25" in home_resp.data
    assert b"GNU Octave" in home_resp.data

    schema_resp = client.get("/api/schema")
    assert schema_resp.status_code == 200
    schema_json = schema_resp.get_json()
    lang_desc = schema_json["properties"]["language"]["description"]
    assert "Python 3" in lang_desc
    assert "OpenJDK 25" in lang_desc
    assert "openjdk-25-jdk" in lang_desc
    assert "GNU Octave" in lang_desc

    assert "python" in ag.DEFAULT_LANGUAGE_RUNTIMES
    assert "java" in ag.DEFAULT_LANGUAGE_RUNTIMES
    assert "matlab" in ag.DEFAULT_LANGUAGE_RUNTIMES
    assert isinstance(ag.DEFAULT_RUNTIME_SUMMARY, str)
    assert isinstance(ag.DEFAULT_RUNTIME_TIP, str)


def test_api_normalize_and_lint_routes(client):
    assert client.post("/api/normalize", json={}).status_code == 400
    assert client.post("/api/lint", json={}).status_code == 400

    config = {
        "version": __version__,
        "language": "python",
        "setup_commands": ["  pip install requests  ", ""],
        "required_submission_files": ["solution.py", "  extra.py  ", ""],
        "required_autograder_files": ["  input.txt  ", ""],
        "questions": [
            {
                "name": "Q1",
                "marking_items": [
                    {
                        "name": "Check",
                        "target_file": "solution.py",
                        "total_mark": 10.0,
                        "type": "program_output_test",
                        "expected_output": "ok",
                    }
                ],
            }
        ],
    }
    norm_resp = client.post("/api/normalize", json=config)
    assert norm_resp.status_code == 200
    norm_data = norm_resp.get_json()
    assert norm_data["success"] is True
    assert norm_data["normalized"]["setup_commands"] == ["pip install requests"]
    assert norm_data["normalized"]["required_submission_files"] == ["solution.py", "extra.py"]
    assert norm_data["normalized"]["required_autograder_files"] == ["input.txt"]

    lint_resp = client.post("/api/lint", json=config)
    assert lint_resp.status_code == 200
    lint_data = lint_resp.get_json()
    assert lint_data["success"] is True
    assert lint_data["report"]["valid"] is True
    assert lint_data["report"]["quality_score"] == 100


def test_upload_config_error_branches(client):
    import io

    resp_missing = client.post("/upload-config", data={}, content_type="multipart/form-data")
    assert resp_missing.status_code == 400

    resp_empty_name = client.post(
        "/upload-config",
        data={"config_file": (io.BytesIO(b""), "")},
        content_type="multipart/form-data",
    )
    assert resp_empty_name.status_code == 400

    resp_wrong_ext = client.post(
        "/upload-config",
        data={"config_file": (io.BytesIO(b"{}"), "config.json")},
        content_type="multipart/form-data",
    )
    assert resp_wrong_ext.status_code == 400

    resp_invalid_cfg = client.post(
        "/upload-config",
        data={"config_file": (io.BytesIO(b"language: python\n"), "config.yaml")},
        content_type="multipart/form-data",
    )
    assert resp_invalid_cfg.status_code == 400
    assert "validation_errors" in resp_invalid_cfg.get_json()


def test_vercel_entrypoint():
    from api.index import app as vercel_app

    assert vercel_app is app
