"""
Tests for the root endpoint (GET /).
Uses Arrange-Act-Assert (AAA) pattern for clarity.
"""
import pytest


def test_root_redirects_to_static_index(client):
    """
    Test that GET / redirects to /static/index.html
    
    ARRANGE: Client is ready (provided by fixture)
    ACT: Make a GET request to root
    ASSERT: Verify 307 redirect and location header
    """
    # ARRANGE
    # (client fixture already set up)
    
    # ACT
    response = client.get("/", follow_redirects=False)
    
    # ASSERT
    assert response.status_code == 307, "Should return 307 redirect status"
    assert "/static/index.html" in response.headers["location"], "Should redirect to /static/index.html"
