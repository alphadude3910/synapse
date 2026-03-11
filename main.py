# main.py - Deploy this to Render
from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker, Session, declarative_base

DATABASE_URL = "sqlite:///./synapse.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    sender = Column(String)
    receiver = Column(String)
    text = Column(Text)

Base.metadata.create_all(bind=engine)
app = FastAPI()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.post("/send")
def send(msg: dict, db: Session = Depends(get_db)):
    db.add(Message(sender=msg['sender'], receiver=msg['receiver'], text=msg['text']))
    db.commit()
    return {"status": "success"}

@app.get("/inbox/{name}")
def inbox(name: str, db: Session = Depends(get_db)):
    msgs = db.query(Message).filter(Message.receiver == name).all()
    results = [{"id": m.id, "sender": m.sender, "text": m.text} for m in msgs]
    ids = [m.id for m in msgs]
    db.query(Message).filter(Message.id.in_(ids)).delete(synchronize_session=False)
    db.commit()
    return {"messages": results}