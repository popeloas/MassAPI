from sqlalchemy import Column, String, Integer, Boolean, Float, ForeignKey, Text, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class CustomerApp(Base):
    __tablename__ = 'customer_app'

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer)
    application_uuid = Column(String)


class List(Base):
    __tablename__ = 'list'

    id = Column(Integer, primary_key=True)
    mass_id = Column(Integer, index=True)
    mass_name = Column(String)
    customer_app_id = Column(Integer, ForeignKey('customer_app.id'))
    description = Column(String)
    customer_app = relationship("CustomerApp")


class Attributes(Base):
    __tablename__ = 'attributes'

    id = Column(Integer, primary_key=True)
    mass_id = Column(Integer, index=True)
    file_id = Column(Integer)
    file_size = Column(Integer)
    file_name = Column(String)
    file_extension = Column(String)
    path = Column(String)
    bucket = Column(String)
    file_type = Column(Integer)
    service_type = Column(Integer)
    date_upload = Column(String)
    full_path = Column(String)
    duration = Column(Integer)
    text = Column(Text)
    file_metadata_synthesis_lang = Column(String)
    file_metadata_synthesis_voice = Column(String)
    file_metadata_synthesis_emotion = Column(String)
    file_metadata_synthesis_speed = Column(Float)
    file_metadata_synthesis_loudness_normalization = Column(Integer)
    file_metadata_synthesis_metadata_text = Column(Text)