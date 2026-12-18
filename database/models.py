from sqlalchemy import Column, Integer, String, ForeignKey, Date
from sqlalchemy.orm import declarative_base, relationship
import datetime

Base = declarative_base()

class User(Base):
   __tablename__ = "users"
   id = Column(Integer, primary_key=True)
   name = Column(String)

   pets = relationship("Pet", back_populates="owner")

class Pet(Base):
    __tablename__ = "pets"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    pet_type = Column(String)
    breed = Column(String)
    age = Column(Integer)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="pets")
    vaccinations = relationship("Vaccination", back_populates="pet")
    medications = relationship("Medication", back_populates="pet")
    notes = relationship("Note", back_populates="pet")

class Vaccination(Base):
    __tablename__ = "vaccinations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    vaccine_type = Column(String)
    date = Column(Date)
    pet_id = Column(Integer, ForeignKey("pets.id"))

    pet = relationship("Pet", back_populates="vaccinations")

class Medication(Base):
    __tablename__ = 'medications'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    start_date = Column(Date)
    end_date = Column(Date)
    frequency = Column(String)
    note = Column(String, nullable=True)
    pet_id = Column(Integer, ForeignKey('pets.id'))

    pet = relationship("Pet", back_populates="medications")

class Note(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String)
    creation_date = Column(Date, default=datetime.date.today)
    pet_id = Column(Integer, ForeignKey("pets.id"))

    pet = relationship("Pet", back_populates="notes")