"""
seed_data.py - Insert demo records on first launch
Called only when the DB has no properties yet (fresh install).
"""
from database import Database


def seed():
    db = Database()

    # ── Properties ────────────────────────────────────────────────────────────
    db.execute("""INSERT OR IGNORE INTO properties (id,name,property_type,location,description)
        VALUES
        (1,'Borei Piphup Thmey','Apartment','Phnom Penh, Chamkarmon','Modern apartment complex'),
        (2,'Diamond Island Tower','Condominium','Phnom Penh, Tonle Bassac','Luxury riverside condo'),
        (3,'Golden Villa Estate','Villa','Siem Reap, Sala Kamreuk','Quiet garden villas'),
        (4,'Riverside Commercial Hub','Commercial','Phnom Penh, BKK1','Prime commercial spaces')
    """)

    # ── Units ─────────────────────────────────────────────────────────────────
    db.execute("""INSERT OR IGNORE INTO units
        (id,property_id,unit_number,floor,size_sqm,bedrooms,bathrooms,price,status) VALUES
        (1,1,'A101',1,55,1,1,45000,'Available'),
        (2,1,'A102',1,65,2,1,62000,'Available'),
        (3,1,'B201',2,80,2,2,85000,'Sold'),
        (4,1,'B202',2,80,2,2,85000,'Rented'),
        (5,2,'DI-501',5,120,3,2,220000,'Available'),
        (6,2,'DI-502',5,135,3,2,245000,'Available'),
        (7,2,'DI-1001',10,200,4,3,410000,'Sold'),
        (8,3,'V-01',1,180,3,2,185000,'Available'),
        (9,3,'V-02',1,200,4,3,220000,'Rented'),
        (10,4,'C-G1',0,300,0,2,580000,'Available')
    """)

    # ── Agents ────────────────────────────────────────────────────────────────
    db.execute("""INSERT OR IGNORE INTO agents
        (id,name,phone,email,commission_rate,hire_date,is_active) VALUES
        (1,'Sophea Chan','012-345-678','sophea@ppi.edu.kh',3.0,'2022-01-15',1),
        (2,'Dara Kim','011-223-344','dara@ppi.edu.kh',2.5,'2021-06-01',1),
        (3,'Mony Sok','077-112-233','mony@ppi.edu.kh',3.5,'2023-03-10',1),
        (4,'Linda Pich','099-887-766','linda@ppi.edu.kh',2.0,'2020-09-20',0)
    """)

    # ── Contracts ─────────────────────────────────────────────────────────────
    db.execute("""INSERT OR IGNORE INTO contracts
        (id,unit_id,agent_id,contract_type,customer_name,customer_phone,
         customer_email,start_date,end_date,total_price,status) VALUES
        (1,3,1,'Sale','Mr. Heng Vuth','012-111-000','heng@email.com',
         '2024-01-10','','85000','Active'),
        (2,4,2,'Rent','Ms. Sreyla Noun','011-222-111','sreyla@email.com',
         '2024-02-01','2025-02-01','8500','Active'),
        (3,7,3,'Sale','Bounchan Corp','023-456-789','bc@corp.com',
         '2024-03-15','','410000','Completed'),
        (4,9,1,'Rent','Mr. David Lee','070-333-444','david@email.com',
         '2024-04-01','2025-04-01','18000','Active')
    """)

    # ── Payments ──────────────────────────────────────────────────────────────
    db.execute("""INSERT OR IGNORE INTO payments
        (id,contract_id,amount,payment_date,payment_method,status,notes) VALUES
        (1,1,42500,'2024-01-10','Bank Transfer','Paid','50% down payment'),
        (2,1,42500,'2024-06-10','Bank Transfer','Paid','Final payment'),
        (3,2,8500,'2024-02-01','Cash','Paid','First year rent'),
        (4,3,200000,'2024-03-15','Bank Transfer','Paid','Initial payment'),
        (5,3,210000,'2024-04-15','Bank Transfer','Paid','Final payment'),
        (6,4,18000,'2024-04-01','Cash','Paid','Annual rent'),
        (7,2,8500,'2025-02-01','Cash','Pending','Second year renewal'),
        (8,4,18000,'2025-04-01','Cash','Overdue','Annual rent overdue')
    """)

    db._conn.commit()
    print("✅  Demo data seeded successfully.")