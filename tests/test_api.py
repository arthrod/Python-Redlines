import pytest
from httpx import AsyncClient, ASGITransport
from python_redlines.api import app, MAX_FILE_SIZE

TEST_API_TOKEN = "test-token"


@pytest.fixture
def headers():
    return {"X-Api-Token": TEST_API_TOKEN}


@pytest.fixture(autouse=True)
def set_api_token(monkeypatch):
    monkeypatch.setenv("API_TOKEN", TEST_API_TOKEN)


@pytest.mark.asyncio
async def test_redline_single(headers):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with open("tests/test_data/original.docx", "rb") as original_file:
            with open("tests/test_data/modified.docx", "rb") as modified_file:
                files = {
                    "original": ("original.docx", original_file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                    "modified": ("modified.docx", modified_file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                }
                data = {"author_tag": "test_author"}
                response = await client.post("/redline/single", files=files, data=data, headers=headers)

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    assert "attachment; filename=redline.docx" in response.headers["content-disposition"]


@pytest.mark.asyncio
async def test_redline_double(headers):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with open("tests/test_data/original.docx", "rb") as original_file:
            with open("tests/test_data/modified.docx", "rb") as modified_file:
                files = {
                    "original": ("original.docx", original_file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                    "modified": ("modified.docx", modified_file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                }
                data = {"author_tag": "test_author"}
                response = await client.post("/redline/double", files=files, data=data, headers=headers)

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert "attachment; filename=redlines.zip" in response.headers["content-disposition"]


@pytest.mark.asyncio
async def test_redline_single_no_token():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/redline/single")
    assert response.status_code == 422  # Validation error for missing header


@pytest.mark.asyncio
async def test_redline_single_invalid_token():
    headers = {"X-Api-Token": "invalid-token"}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with open("tests/test_data/original.docx", "rb") as original_file:
            with open("tests/test_data/modified.docx", "rb") as modified_file:
                files = {
                    "original": ("original.docx", original_file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                    "modified": ("modified.docx", modified_file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                }
                data = {"author_tag": "test_author"}
                response = await client.post("/redline/single", files=files, data=data, headers=headers)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_file_size_limit(headers):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Create a dummy file larger than the limit
        large_file_content = b"a" * (MAX_FILE_SIZE + 1)
        files = {
            "original": ("large.docx", large_file_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
            "modified": ("modified.docx", open("tests/test_data/modified.docx", "rb"), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        }
        data = {"author_tag": "test_author"}
        response = await client.post("/redline/single", files=files, data=data, headers=headers)

    assert response.status_code == 413