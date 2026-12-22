"""Demo data = the 13 orders / 5 partners / 4 expenses of the original finance.html prototype. Tests and the UI mock use it."""
from decimal import Decimal

from apps.finance.orders.domain import OrderFinancials

PARTNERS = [
    {'id': 'chef-01', 'name': 'Aini binti Kassim', 'brand': "Aini's Sambal & Lauk Kampung"},
    {'id': 'chef-02', 'name': 'Rizal bin Ahmad', 'brand': 'Rizal Nasi Lemak Kukus Royale'},
    {'id': 'chef-03', 'name': 'Siti Sarah Abdullah', 'brand': 'Kak Siti Western Grill & Pasta'},
    {'id': 'chef-04', 'name': 'Wong Chee Keong', 'brand': 'Uncle Wong Hainan Delights'},
    {'id': 'chef-05', 'name': 'Danial Ariff', 'brand': 'Danial Artisanal Pastries & Sourdough'},
]

ORDERS = [
    {'ref': 'MAK-2026-1001', 'at': '2026-10-01T10:15:00Z', 'chef': 'chef-01', 'customer': 'Farid Kamil', 'food': 40, 'fee': 1.5, 'delivery_fee': 7, 'tng_id': 'TNG9823101', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8801', 'lalamove_cost': 6.5, 'delivery_status': 'DELIVERED', 'commission': 4, 'partner_share': 36, 'mdr': 0.58, 'margin': 0.5, 'net': 5.42},
    {'ref': 'MAK-2026-1002', 'at': '2026-10-01T10:45:00Z', 'chef': 'chef-02', 'customer': 'Nurul Huda', 'food': 25, 'fee': 1.5, 'delivery_fee': 5.5, 'tng_id': 'TNG9823102', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8802', 'lalamove_cost': 5.5, 'delivery_status': 'DELIVERED', 'commission': 2.5, 'partner_share': 22.5, 'mdr': 0.38, 'margin': 0, 'net': 3.62},
    {'ref': 'MAK-2026-1003', 'at': '2026-10-01T11:10:00Z', 'chef': 'chef-03', 'customer': 'Bryan Tan', 'food': 74, 'fee': 1.5, 'delivery_fee': 8, 'tng_id': 'TNG9823103', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8803', 'lalamove_cost': 9, 'delivery_status': 'DELIVERED', 'commission': 7.4, 'partner_share': 66.6, 'mdr': 1, 'margin': -1, 'net': 6.9},
    {'ref': 'MAK-2026-1004', 'at': '2026-10-01T11:40:00Z', 'chef': 'chef-04', 'customer': 'Lee Wei Lun', 'food': 20, 'fee': 1.5, 'delivery_fee': 5, 'tng_id': 'TNG9823104', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8804', 'lalamove_cost': 5, 'delivery_status': 'DELIVERED', 'commission': 2, 'partner_share': 18, 'mdr': 0.32, 'margin': 0, 'net': 3.18},
    {'ref': 'MAK-2026-1005', 'at': '2026-10-01T12:05:00Z', 'chef': 'chef-05', 'customer': 'Sangeetha Devi', 'food': 45, 'fee': 2, 'delivery_fee': 8, 'tng_id': 'TNG9823105', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8805', 'lalamove_cost': 7, 'delivery_status': 'DELIVERED', 'commission': 4.5, 'partner_share': 40.5, 'mdr': 0.66, 'margin': 1, 'net': 6.84},
    {'ref': 'MAK-2026-1006', 'at': '2026-10-01T12:30:00Z', 'chef': 'chef-01', 'customer': 'Azman Hashim', 'food': 52, 'fee': 2, 'delivery_fee': 8, 'tng_id': 'TNG9823106', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8806', 'lalamove_cost': 8, 'delivery_status': 'DELIVERED', 'commission': 5.2, 'partner_share': 46.8, 'mdr': 0.74, 'margin': 0, 'net': 6.46},
    {'ref': 'MAK-2026-1007', 'at': '2026-10-01T12:50:00Z', 'chef': 'chef-03', 'customer': 'Khairul Aming', 'food': 72, 'fee': 2, 'delivery_fee': 14.5, 'tng_id': 'TNG9823107', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8807', 'lalamove_cost': 11.5, 'delivery_status': 'DELIVERED', 'commission': 7.2, 'partner_share': 64.8, 'mdr': 1.06, 'margin': 3, 'net': 11.14},
    {'ref': 'MAK-2026-1008', 'at': '2026-10-01T13:15:00Z', 'chef': 'chef-02', 'customer': 'Zainab binti Sulaiman', 'food': 33, 'fee': 1.5, 'delivery_fee': 6.5, 'tng_id': 'TNG9823108', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8808', 'lalamove_cost': 6, 'delivery_status': 'DELIVERED', 'commission': 3.3, 'partner_share': 29.7, 'mdr': 0.49, 'margin': 0.5, 'net': 4.81},
    {'ref': 'MAK-2026-1009', 'at': '2026-10-01T13:30:00Z', 'chef': 'chef-04', 'customer': 'Chloe Wong', 'food': 29, 'fee': 1.5, 'delivery_fee': 4.5, 'tng_id': 'TNG9823109', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8809', 'lalamove_cost': 6, 'delivery_status': 'DELIVERED', 'commission': 2.9, 'partner_share': 26.1, 'mdr': 0.42, 'margin': -1.5, 'net': 2.48},
    {'ref': 'MAK-2026-1010', 'at': '2026-10-01T13:45:00Z', 'chef': 'chef-05', 'customer': 'Ahmad Albab Enterprise', 'food': 95, 'fee': 3, 'delivery_fee': 12, 'tng_id': 'TNG9823110', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8810', 'lalamove_cost': 14, 'delivery_status': 'DELIVERED', 'commission': 9.5, 'partner_share': 85.5, 'mdr': 1.32, 'margin': -2, 'net': 9.18},
    {'ref': 'MAK-2026-1011', 'at': '2026-10-01T14:05:00Z', 'chef': 'chef-02', 'customer': 'Dato Sri Rahim', 'food': 22, 'fee': 1.5, 'delivery_fee': 5.5, 'tng_id': 'TNG9823111', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8811', 'lalamove_cost': 5, 'delivery_status': 'DELIVERED', 'commission': 2.2, 'partner_share': 19.8, 'mdr': 0.35, 'margin': 0.5, 'net': 3.85},
    {'ref': 'MAK-2026-1012', 'at': '2026-10-01T14:20:00Z', 'chef': 'chef-01', 'customer': 'Melissa Tan', 'food': 48, 'fee': 2, 'delivery_fee': 8, 'tng_id': 'TNG9823112', 'tng_status': 'MATCHED', 'delivery_ref': 'LLM-DISP-8812', 'lalamove_cost': 7.5, 'delivery_status': 'DELIVERED', 'commission': 4.8, 'partner_share': 43.2, 'mdr': 0.7, 'margin': 0.5, 'net': 6.6},
    {'ref': 'MAK-2026-1013', 'at': '2026-10-01T15:10:00Z', 'chef': 'chef-03', 'customer': 'Jason Lee', 'food': 42, 'fee': 2, 'delivery_fee': 7.5, 'tng_id': 'TNG9823113', 'tng_status': 'PENDING_SETTLEMENT', 'delivery_ref': 'LLM-DISP-8813', 'lalamove_cost': 7, 'delivery_status': 'DISPATCHED', 'commission': 4.2, 'partner_share': 37.8, 'mdr': 0.62, 'margin': 0.5, 'net': 6.08},
]

EXPENSES = [
    {'id': 'OPEX-001', 'date': '2026-10-01', 'category': 'SALES_MARKETING', 'subcategory': 'ADVERTISING', 'cost_type': 'VARIABLE', 'vendor': 'Meta Platforms', 'title': 'Meta & Instagram Ads (Klang Valley Foodie campaign)', 'amount': 45, 'recurring': True, 'method': 'Corporate Credit Card'},
    {'id': 'OPEX-002', 'date': '2026-10-01', 'category': 'PLATFORM_OPERATIONS', 'subcategory': 'PACKAGING_SUBSIDY', 'cost_type': 'ONE_OFF', 'vendor': '', 'title': 'Eco Food Thermal Delivery Bags & Foil Liners', 'amount': 25, 'recurring': False, 'method': 'Corporate Bank'},
    {'id': 'OPEX-003', 'date': '2026-10-01', 'category': 'TECHNOLOGY', 'subcategory': 'CLOUD_HOSTING', 'cost_type': 'VARIABLE', 'vendor': 'Amazon Web Services', 'title': 'Cloud Server & Database (Cloudways / AWS)', 'amount': 12, 'recurring': True, 'method': 'Corporate Card'},
    {'id': 'OPEX-004', 'date': '2026-10-01', 'category': 'PREMISES', 'subcategory': 'ELECTRICITY', 'cost_type': 'VARIABLE', 'vendor': 'Building management', 'title': 'Office electricity bill (June to August)', 'amount': 35, 'recurring': True, 'method': 'Direct Bank Transfer', 'service_start': '2026-06-01', 'service_end': '2026-08-31'},
]


TNG_CSV = """SettlementDate,TransactionId,OrderReference,GrossAmount,MdrRate,MdrAmount,NetSettlementAmount,Currency
2026-10-01,TNG9823101,MAK-2026-1001,48.50,1.2%,0.58,47.92,MYR
2026-10-01,TNG9823102,MAK-2026-1002,32.00,1.2%,0.38,31.62,MYR
2026-10-01,TNG9823103,MAK-2026-1003,74.00,1.2%,0.89,73.11,MYR
2026-10-01,TNG9823104,MAK-2026-1004,26.50,1.2%,0.32,26.18,MYR
2026-10-01,TNG9823105,MAK-2026-1005,55.00,1.2%,0.66,54.34,MYR
2026-10-01,TNG9823106,MAK-2026-1006,62.00,1.2%,0.74,61.26,MYR
2026-10-01,TNG9823107,MAK-2026-1007,88.50,1.2%,1.06,87.44,MYR
2026-10-01,TNG9823108,MAK-2026-1008,41.00,1.2%,0.49,40.51,MYR
2026-10-01,TNG9823109,MAK-2026-1009,35.00,1.2%,0.42,34.58,MYR
2026-10-01,TNG9823110,MAK-2026-1010,110.00,1.2%,1.32,108.68,MYR
2026-10-01,TNG9823111,MAK-2026-1011,29.00,1.2%,0.35,28.65,MYR
2026-10-01,TNG9823112,MAK-2026-1012,58.00,1.2%,0.70,57.30,MYR
2026-10-01,TNG9823113,MAK-2026-1013,51.50,1.2%,0.62,50.88,MYR
"""

LALAMOVE_CSV = """CompletionDate,LalamoveOrderId,ClientOrderId,VehicleType,DriverName,PlateNumber,BaseFare,Surcharges,TotalCharged,Status
2026-10-01 10:42,LLM-DISP-8801,MAK-2026-1001,MOTORCYCLE,Driver A,-,5.50,1.00,6.50,COMPLETED
2026-10-01 11:15,LLM-DISP-8802,MAK-2026-1002,MOTORCYCLE,Driver B,-,5.50,0.00,5.50,COMPLETED
2026-10-01 11:45,LLM-DISP-8803,MAK-2026-1003,MOTORCYCLE,Driver C,-,7.50,1.50,9.00,COMPLETED
2026-10-01 12:05,LLM-DISP-8804,MAK-2026-1004,MOTORCYCLE,Driver D,-,5.00,0.00,5.00,COMPLETED
2026-10-01 12:35,LLM-DISP-8805,MAK-2026-1005,MOTORCYCLE,Driver E,-,6.00,1.00,7.00,COMPLETED
2026-10-01 13:00,LLM-DISP-8806,MAK-2026-1006,MOTORCYCLE,Driver F,-,6.50,1.50,8.00,COMPLETED
2026-10-01 13:25,LLM-DISP-8807,MAK-2026-1007,CAR,Driver G,-,9.50,2.00,11.50,COMPLETED
2026-10-01 13:45,LLM-DISP-8808,MAK-2026-1008,MOTORCYCLE,Driver H,-,5.00,1.00,6.00,COMPLETED
2026-10-01 14:00,LLM-DISP-8809,MAK-2026-1009,MOTORCYCLE,Driver I,-,5.00,1.00,6.00,COMPLETED
2026-10-01 14:20,LLM-DISP-8810,MAK-2026-1010,CAR,Driver J,-,10.00,4.00,14.00,COMPLETED
2026-10-01 14:35,LLM-DISP-8811,MAK-2026-1011,MOTORCYCLE,Driver K,-,5.00,0.00,5.00,COMPLETED
2026-10-01 14:50,LLM-DISP-8812,MAK-2026-1012,MOTORCYCLE,Driver L,-,6.00,1.50,7.50,COMPLETED
2026-10-01 15:30,LLM-DISP-8813,MAK-2026-1013,MOTORCYCLE,Driver M,-,5.50,1.50,7.00,COMPLETED
2026-10-01 15:55,LLM-DISP-9999,EXTERNAL-UNREGISTERED,MOTORCYCLE,Unknown,-,8.00,0.00,8.00,COMPLETED
"""


def _d(x):
    return Decimal(str(x))


def demo_financials():
    """The 13 demo orders as OrderFinancials, exactly as the HTML prototype holds them."""
    return [
        OrderFinancials(
            total_amount=_d(o["food"]) + _d(o["fee"]) + _d(o["delivery_fee"]), food_subtotal=_d(o["food"]),
            platform_fee=_d(o["fee"]), customer_delivery_fee=_d(o["delivery_fee"]), commission_amount=_d(o["commission"]),
            partner_share=_d(o["partner_share"]), mdr_amount=_d(o["mdr"]), lalamove_cost=_d(o["lalamove_cost"]),
        )
        for o in ORDERS
    ]


def demo_opex_total():
    return sum((_d(e["amount"]) for e in EXPENSES), Decimal("0.00"))
