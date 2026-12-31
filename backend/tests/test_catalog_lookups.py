def test_reference_catalog_endpoints_return_stable_lists(api_client):
    for path in ("/api/v1/cities", "/api/v1/hotel-categories", "/api/v1/currencies"):
        response=api_client.get(path)
        assert response.status_code==200,response.text
        assert isinstance(response.json(),list)
