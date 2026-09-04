import os, asyncio
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
from motor.motor_asyncio import AsyncIOMotorClient

async def main():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    for coll in ("zones", "shelters", "roads", "responder_units", "incident_timeline", "simulation_state"):
        res = await db[coll].delete_many({"district": "Foo"})
        print(coll, "Foo removed:", res.deleted_count)
    r = await db.citizen_reports.delete_many({"citizen_name": "TEST_QA_Citizen"})
    print("citizen_reports TEST_QA removed:", r.deleted_count)
    r = await db.incident_timeline.delete_many({"description": {"$regex": "TEST_QA"}})
    print("timeline TEST_QA removed:", r.deleted_count)
    stale = await db.incident_timeline.find({"district": "Cuttack", "description": {"$regex": "Periyar"}}, {"_id": 0, "id": 1, "description": 1}).to_list(20)
    print("STALE Cuttack rows still present (left for dev):", stale)

asyncio.run(main())
