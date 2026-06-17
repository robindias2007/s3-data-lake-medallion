"""
Generate large UK motor insurance dataset for medallion architecture project.
~2M total rows across 3 files: claims (1M), policies (500K), customers (500K)
Includes intentional quality issues for bronze→silver cleaning.
"""
import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(OUTPUT_DIR, exist_ok=True)

UK_CITIES = ['Manchester', 'London', 'Birmingham', 'Leeds', 'Liverpool', 'Bristol',
             'Sheffield', 'Newcastle', 'Nottingham', 'Glasgow', 'Edinburgh', 'Cardiff']
POSTCODES = ['M1 4', 'SW1A 1', 'B1 1', 'LS1 5', 'L1 8', 'BS1 6', 'S1 2', 'NE1 7']
MAKES = ['Ford', 'Vauxhall', 'Volkswagen', 'BMW', 'Audi', 'Toyota', 'Honda', 'Nissan',
         'Mercedes', 'Kia', 'Hyundai', 'Peugeot', 'Renault', 'Skoda', 'SEAT', 'Mazda']
MODELS = {'Ford': ['Fiesta', 'Focus', 'Puma', 'Kuga'], 'Vauxhall': ['Corsa', 'Astra', 'Mokka'],
           'Volkswagen': ['Golf', 'Polo', 'Tiguan'], 'BMW': ['1 Series', '3 Series', 'X1'],
           'Audi': ['A1', 'A3', 'A4', 'Q3'], 'Toyota': ['Yaris', 'Corolla', 'RAV4'],
           'Honda': ['Civic', 'Jazz', 'HR-V'], 'Nissan': ['Qashqai', 'Juke', 'Leaf'],
           'Mercedes': ['A-Class', 'C-Class', 'GLA'], 'Kia': ['Sportage', 'Ceed', 'Niro'],
           'Hyundai': ['Tucson', 'i10', 'Kona'], 'Peugeot': ['208', '308', '2008'],
           'Renault': ['Clio', 'Captur', 'Megane'], 'Skoda': ['Octavia', 'Fabia', 'Karoq'],
           'SEAT': ['Ibiza', 'Leon', 'Arona'], 'Mazda': ['CX-5', 'Mazda3', 'MX-5']}
CLAIM_TYPES = ['Accident', 'Theft', 'Fire', 'Windscreen', 'Third Party', 'Vandalism', 'Flood']
CLAIM_STATUS = ['Open', 'Settled', 'Rejected', 'Under Investigation']
COVER_TYPES = ['Comprehensive', 'Third Party Fire & Theft', 'Third Party Only']
FIRST_NAMES = ['James', 'Oliver', 'Harry', 'Amelia', 'Olivia', 'Isla', 'Mohammed', 'Emily']
LAST_NAMES = ['Smith', 'Jones', 'Williams', 'Taylor', 'Brown', 'Davies', 'Patel', 'Khan']


def random_date(start_year, end_year):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))


def dirty_value(value, null_rate=0.02, corrupt_rate=0.01):
    """Introduce quality issues: nulls, empty strings, bad formats."""
    r = random.random()
    if r < null_rate:
        return ''
    if r < null_rate + corrupt_rate:
        if isinstance(value, str):
            return random.choice([value.upper(), value.lower(), f' {value} ', value[::-1][:5]])
    return value


def generate_customers(n=500_000):
    print(f"Generating {n:,} customers...")
    path = os.path.join(OUTPUT_DIR, 'customers.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['customer_id', 'first_name', 'last_name', 'date_of_birth', 'city',
                    'postcode', 'email', 'phone', 'licence_years', 'ncd_years'])
        for i in range(1, n + 1):
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            dob = random_date(1955, 2000)
            city = random.choice(UK_CITIES)
            postcode = random.choice(POSTCODES) + random.choice('ABCDEFGH') + random.choice('ABCDEFGH')
            email = f"{first.lower()}.{last.lower()}{random.randint(1,999)}@gmail.com"
            phone = f"07{random.randint(100,999)}{random.randint(100000,999999)}"
            licence_yrs = random.randint(0, 40)
            ncd = min(licence_yrs, random.randint(0, 15))
            row = [f"CUST-{i:07d}", dirty_value(first), dirty_value(last),
                   dirty_value(dob.strftime('%Y-%m-%d') if random.random() > 0.03 else dob.strftime('%d/%m/%Y')),
                   dirty_value(city), dirty_value(postcode), dirty_value(email),
                   dirty_value(phone), dirty_value(str(licence_yrs)), dirty_value(str(ncd))]
            w.writerow(row)
    print(f"  ✓ {path} ({os.path.getsize(path) / 1024 / 1024:.1f} MB)")


def generate_policies(n=500_000):
    print(f"Generating {n:,} policies...")
    path = os.path.join(OUTPUT_DIR, 'policies.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['policy_id', 'customer_id', 'vehicle_make', 'vehicle_model', 'vehicle_year',
                    'fuel_type', 'cover_type', 'annual_premium', 'start_date', 'end_date', 'broker'])
        for i in range(1, n + 1):
            cust_id = f"CUST-{random.randint(1, 500_000):07d}"
            make = random.choice(MAKES)
            model = random.choice(MODELS[make])
            year = random.randint(2005, 2025)
            fuel = random.choice(['Petrol', 'Diesel', 'Electric', 'Hybrid'])
            cover = random.choice(COVER_TYPES)
            premium = round(random.uniform(250, 3500), 2)
            start = random_date(2023, 2026)
            end = start + timedelta(days=365)
            broker = random.choice(['Direct Line', 'Admiral', 'Aviva', 'AXA', 'LV=', 'Hastings', ''])
            row = [f"POL-{i:07d}", dirty_value(cust_id), dirty_value(make, 0.005, 0.02),
                   dirty_value(model), dirty_value(str(year)), dirty_value(fuel),
                   dirty_value(cover), dirty_value(str(premium)),
                   dirty_value(start.strftime('%Y-%m-%d')), dirty_value(end.strftime('%Y-%m-%d')),
                   dirty_value(broker)]
            w.writerow(row)
            if random.random() < 0.005:
                w.writerow(row)  # intentional duplicates
    print(f"  ✓ {path} ({os.path.getsize(path) / 1024 / 1024:.1f} MB)")


def generate_claims(n=1_000_000):
    print(f"Generating {n:,} claims...")
    path = os.path.join(OUTPUT_DIR, 'claims.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['claim_id', 'policy_id', 'claim_date', 'claim_type', 'description',
                    'claim_amount', 'settled_amount', 'status', 'assessor_id', 'fraud_flag',
                    'incident_postcode', 'witness_count'])
        for i in range(1, n + 1):
            pol_id = f"POL-{random.randint(1, 500_000):07d}"
            claim_date = random_date(2023, 2026)
            claim_type = random.choice(CLAIM_TYPES)
            amount = round(random.uniform(100, 50000), 2)
            status = random.choice(CLAIM_STATUS)
            settled = round(amount * random.uniform(0.3, 1.0), 2) if status == 'Settled' else 0.0
            if random.random() < 0.005:
                amount = -abs(amount)
            if random.random() < 0.003:
                claim_date = random_date(2027, 2028)
            row = [f"CLM-{i:08d}", dirty_value(pol_id),
                   dirty_value(claim_date.strftime('%Y-%m-%d') if random.random() > 0.02 else claim_date.strftime('%d-%m-%Y')),
                   dirty_value(claim_type), dirty_value(f"{claim_type} incident - ref {i}"),
                   dirty_value(str(amount)), dirty_value(str(settled)), dirty_value(status),
                   dirty_value(f"ASR-{random.randint(1,200):04d}"),
                   dirty_value('Y' if random.random() < 0.04 else 'N'),
                   dirty_value(random.choice(POSTCODES) + random.choice('ABCDEFGH') + random.choice('ABCDEFGH')),
                   dirty_value(str(random.randint(0, 4)))]
            w.writerow(row)
    print(f"  ✓ {path} ({os.path.getsize(path) / 1024 / 1024:.1f} MB)")


if __name__ == '__main__':
    print("=" * 60)
    print("UK Motor Insurance Dataset Generator")
    print("Target: ~2M rows with intentional quality issues")
    print("=" * 60)
    generate_customers(500_000)
    generate_policies(500_000)
    generate_claims(1_000_000)
    print("\nDONE. Quality issues injected:")
    print("  • ~2% null/empty values")
    print("  • ~1% corrupted values (wrong case, whitespace)")
    print("  • ~3% mixed date formats")
    print("  • ~0.5% duplicate rows")
    print("  • ~0.5% negative claim amounts")
    print("  • ~0.3% future dates")
