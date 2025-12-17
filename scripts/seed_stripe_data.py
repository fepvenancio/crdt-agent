"""
Seed Stripe test account with sample data for testing StripeAgent.

Uses Stripe test PaymentMethods (pm_card_visa, etc.) - no real cards needed.
"""

import os
import stripe
from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.getenv("STRIPE_API_KEY")


def create_test_data():
    """Create test customers, charges, and subscriptions."""

    print("Seeding Stripe test account...")
    print("=" * 50)

    # 1. Create test customers
    print("\n[1/4] Creating customers...")
    customers = []
    customer_data = [
        {"name": "Alice Johnson", "email": "alice@test.com"},
        {"name": "Bob Smith", "email": "bob@test.com"},
        {"name": "Charlie Brown", "email": "charlie@test.com"},
        {"name": "Diana Prince", "email": "diana@test.com"},
        {"name": "Eve Wilson", "email": "eve@test.com"},
    ]

    for data in customer_data:
        customer = stripe.Customer.create(**data)
        customers.append(customer)
        print(f"  Created customer: {data['name']}")

    # 2. Attach payment methods to customers
    print("\n[2/4] Attaching payment methods...")
    payment_methods = [
        "pm_card_visa",
        "pm_card_mastercard",
        "pm_card_amex",
        "pm_card_visa_debit",
        "pm_card_mastercard_prepaid",
    ]

    for i, customer in enumerate(customers):
        pm = stripe.PaymentMethod.attach(
            payment_methods[i % len(payment_methods)],
            customer=customer.id,
        )
        # Set as default
        stripe.Customer.modify(
            customer.id,
            invoice_settings={"default_payment_method": pm.id}
        )
        print(f"  Attached {payment_methods[i % len(payment_methods)]} to {customer.name}")

    # 3. Create some one-time charges
    print("\n[3/4] Creating charges...")
    charge_amounts = [2500, 5000, 7500, 1500, 3000, 15000, 500, 9900]  # in cents

    for i, amount in enumerate(charge_amounts):
        customer = customers[i % len(customers)]

        # Create a PaymentIntent (modern approach)
        intent = stripe.PaymentIntent.create(
            amount=amount,
            currency="usd",
            customer=customer.id,
            payment_method="pm_card_visa",
            confirm=True,
            automatic_payment_methods={"enabled": True, "allow_redirects": "never"},
        )
        print(f"  Charge ${amount/100:.2f} for {customer.name} - {intent.status}")

    # 4. Create a product and subscription
    print("\n[4/4] Creating subscriptions...")

    # Create a product
    product = stripe.Product.create(
        name="Pro Plan",
        description="Monthly subscription for premium features"
    )
    print(f"  Created product: {product.name}")

    # Create a price (monthly subscription)
    price = stripe.Price.create(
        product=product.id,
        unit_amount=2999,  # $29.99
        currency="usd",
        recurring={"interval": "month"}
    )
    print(f"  Created price: ${price.unit_amount/100:.2f}/month")

    # Create subscriptions for some customers
    for customer in customers[:3]:  # First 3 customers get subscriptions
        # Get the customer's default payment method
        cust_data = stripe.Customer.retrieve(customer.id)
        default_pm = cust_data.invoice_settings.default_payment_method

        sub = stripe.Subscription.create(
            customer=customer.id,
            items=[{"price": price.id}],
            default_payment_method=default_pm,
        )
        print(f"  Subscription for {customer.name}: {sub.status}")

    print("\n" + "=" * 50)
    print("Done! Test data created successfully.")
    print("\nSummary:")
    print(f"  - {len(customers)} customers")
    print(f"  - {len(charge_amounts)} charges")
    print(f"  - 3 active subscriptions ($29.99/month each)")
    print(f"  - MRR: $89.97")
    print("\nRun 'python -m examples.stripe_demo' to analyze this data.")


if __name__ == "__main__":
    create_test_data()
