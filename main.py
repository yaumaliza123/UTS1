from sqlmodel import Field, Session, SQLModel, create_engine, select
from fastapi import FastAPI, HTTPException
from typing import List

class Kabupaten(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nama: str


# db_url = "postgresql+psycopg2://postgres:yaumaliza@localhost:5433/kabupaten_db"
# connect_args = {"check_same_thread":False}
# engine = create_engine(db_url)

# kbn_1 = Kabupaten(nama="Aceh Tengah")
# kbn_2 = Kabupaten(nama="Aceh besar")
# kbn_3 = Kabupaten(nama="Aceh Utara")


# SQLModel.metadata.create_all(engine)

# with Session(engine) as session:
#     session.add(kbn_1)
#     session.add(kbn_2)
#     session.add(kbn_3)
#     session.commit()

# --- DATABASE SETUP ---
db_url = "postgresql+psycopg2://postgres:yaumaliza@host.docker.internal:5433/kabupaten_db"
engine = create_engine(db_url)

app = FastAPI()

# --- CREATE TABLE SAAT STARTUP ---
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

# --- GET SEMUA DATA ---
@app.get("/kabupaten/", response_model=List[Kabupaten])
def get_all_kabupaten():
    with Session(engine) as session:
        statement = select(Kabupaten)
        results = session.exec(statement).all()
        return results

# --- GET BERDASARKAN NAMA ---
@app.get("/kabupaten/{nama}", response_model=Kabupaten)
def get_kabupaten_by_nama(nama: str):
    with Session(engine) as session:
        statement = select(Kabupaten).where(Kabupaten.nama == nama)
        kabupaten = session.exec(statement).first()
        if not kabupaten:
            raise HTTPException(status_code=404, detail="Kabupaten not found")
        return kabupaten

# --- POST / TAMBAH DATA ---
@app.post("/kabupaten/", response_model=Kabupaten)
def create_kabupaten(kabupaten: Kabupaten):
    with Session(engine) as session:
        # Cek apakah nama sudah ada
        statement = select(Kabupaten).where(Kabupaten.nama == kabupaten.nama)
        existing = session.exec(statement).first()
        if existing:
            raise HTTPException(status_code=400, detail="Kabupaten already exists")
        session.add(kabupaten)
        session.commit()
        session.refresh(kabupaten)
        return kabupaten

# --- PUT / UPDATE BERDASARKAN NAMA ---
@app.put("/kabupaten/{nama}", response_model=Kabupaten)
def update_kabupaten(nama: str, data_baru: Kabupaten):
    with Session(engine) as session:
        statement = select(Kabupaten).where(Kabupaten.nama == nama)
        kabupaten = session.exec(statement).first()
        if not kabupaten:
            raise HTTPException(status_code=404, detail="Kabupaten not found")
        kabupaten.nama = data_baru.nama
        session.commit()
        session.refresh(kabupaten)
        return kabupaten

# --- DELETE BERDASARKAN NAMA ---
@app.delete("/kabupaten/{nama}")
def delete_kabupaten(nama: str):
    with Session(engine) as session:
        statement = select(Kabupaten).where(Kabupaten.nama == nama)
        kabupaten = session.exec(statement).first()
        if not kabupaten:
            raise HTTPException(status_code=404, detail="Kabupaten not found")
        session.delete(kabupaten)
        session.commit()
        return {"message": f"Kabupaten '{nama}' deleted successfully"}