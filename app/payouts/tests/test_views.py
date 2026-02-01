from unittest.mock import patch

from payouts.models import Payout, PayoutStatus


class TestPayoutViewSetList:
    def test_list_returns_200(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/")
        data = response.json()

        assert response.status_code == 200
        assert "results" in data
        assert len(data["results"]) == 3

    def test_list_returns_correct_fields(self, api_client, payout):
        response = api_client.get("/api/payouts/")
        data = response.json()
        item = data["results"][0]

        assert response.status_code == 200
        assert len(data["results"]) == 1
        assert "id" in item
        assert "owner" in item
        assert "amount" in item
        assert "currency" in item
        assert "recipient_details" in item
        assert "status" in item
        assert "description" in item
        assert "created_at" in item
        assert "updated_at" in item

    def test_list_excludes_soft_deleted(self, api_client, payout):
        payout.soft_delete()
        response = api_client.get("/api/payouts/")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 0


class TestPayoutViewSetListFilteringAndOrdering:
    def test_filter_by_status_returns_only_matching(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?status=created")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 1
        assert data["results"][0]["status"] == "created"

    def test_filter_by_status_processing_returns_one(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?status=processing")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 1
        assert data["results"][0]["status"] == "processing"

    def test_filter_by_status_completed_returns_one(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?status=completed")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 1
        assert data["results"][0]["status"] == "completed"

    def test_filter_by_status_nonexistent_returns_empty(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?status=nonexistent")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 0

    def test_filter_by_amount_min_150_returns_two(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?amount_min=150")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 1
        assert data["results"][0]["amount"] == "200.00"

    def test_filter_by_amount_max_excludes_larger(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?amount_max=100")

        data = response.json()
        amounts = [float(r["amount"]) for r in data["results"]]

        assert response.status_code == 200
        assert len(data["results"]) == 2
        assert all(a <= 100 for a in amounts)

    def test_filter_by_amount_max_80_returns_one(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?amount_max=80")
        data = response.json()

        assert response.status_code == 200
        assert len(data["results"]) == 1
        assert data["results"][0]["amount"] == "50.00"

    def test_ordering_created_at_asc_oldest_first(self, api_client, payouts_list):
        response = api_client.get("/api/payouts/?ordering=created_at")

        data = response.json()
        created_dates = [r["created_at"] for r in data["results"]]

        assert response.status_code == 200
        assert len(data["results"]) == 3
        assert created_dates == sorted(created_dates)


class TestPayoutViewSetRetrieve:
    def test_retrieve_returns_200(self, api_client, payout):
        response = api_client.get(f"/api/payouts/{payout.id}/")
        assert response.status_code == 200

    def test_retrieve_returns_correct_data(self, api_client, payout):
        response = api_client.get(f"/api/payouts/{payout.id}/")
        data = response.json()

        assert response.status_code == 200
        assert data["id"] == payout.id
        assert data["amount"] == "100.50"
        assert data["currency"] == payout.currency
        assert data["recipient_details"] == payout.recipient_details
        assert data["status"] == payout.status
        assert data["description"] == payout.description

    def test_retrieve_not_found_returns_404(self, api_client):
        response = api_client.get("/api/payouts/777/")
        assert response.status_code == 404

    def test_retrieve_soft_deleted_returns_404(self, api_client, payout):
        payout.soft_delete()
        response = api_client.get(f"/api/payouts/{payout.id}/")
        assert response.status_code == 404


class TestPayoutViewSetUpdate:
    @patch("payouts.views.PayoutProcessingService")
    def test_partial_update_status_returns_200(self, mock_service, api_client, payout):
        mock_service.return_value.update_field = lambda: None
        response = api_client.patch(
            f"/api/payouts/{payout.id}/",
            {"status": PayoutStatus.PROCESSING},
            format="json",
        )
        data = response.json()

        assert response.status_code == 200
        assert data["status"] == PayoutStatus.PROCESSING


class TestPayoutViewSetDelete:
    def test_delete_returns_204(self, api_client, payout):
        response = api_client.delete(f"/api/payouts/{payout.id}/")
        assert response.status_code == 204

    def test_delete_soft_deletes_object(self, api_client, payout):
        payout_id = payout.id
        api_client.delete(f"/api/payouts/{payout_id}/")
        deleted_payout = Payout.objects.with_deleted().get(id=payout_id)
        assert deleted_payout.deleted_at is not None

    def test_delete_not_found_returns_404(self, api_client):
        response = api_client.delete("/api/payouts/777/")
        assert response.status_code == 404
