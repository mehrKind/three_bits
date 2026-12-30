import uuid


class MockGateway:

    name = "mock"

    @staticmethod
    def create_payment(payment):
        """
        شبیه‌سازی درخواست ایجاد پرداخت به درگاه
        """

        authority = f"MOCK-{uuid.uuid4().hex}"

        payment.authority = authority
        payment.save(
            update_fields=[
                "authority",
                "updated_at",
            ]
        )

        return {
            "success": True,
            "authority": authority,
            "payment_url": (
                f"/api/v1/payments/mock/pay/{authority}/"
            ),
        }

    @staticmethod
    def verify_payment(payment):
        """
        شبیه‌سازی verify درگاه
        """

        reference_id = f"MOCK-REF-{uuid.uuid4().hex[:12].upper()}"

        return {
            "success": True,
            "reference_id": reference_id,
        }