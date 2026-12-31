def test_dashboard_summary_returns_real_operational_metrics(api_client):
    response = api_client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["hotels_active"] >= 1
    assert payload["rooms_total"] >= payload["rooms_occupied"]
    assert 0 <= payload["occupancy_percent"] <= 100
    assert isinstance(payload["monthly_revenue_by_currency"], list)
    assert isinstance(payload["recent_reservations"], list)


def test_dashboard_summary_rejects_unknown_hotel(api_client):
    response = api_client.get("/api/v1/dashboard/summary?id_hotel=999999")
    assert response.status_code == 404
