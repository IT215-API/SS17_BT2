from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey, Table, MetaData
from sqlalchemy.orm import relationship, sessionmaker, declarative_base

# Khai báo Base cho các Class Model
Base = declarative_base()

# Khai báo bảng trung gian cho quan hệ N-N giữa Patient và Medication
# Sử dụng MetaData để khai báo bảng trung gian
metadata = MetaData()
patient_medication = Table(
    'patient_medication',
    metadata,
    Column('patient_id', Integer, ForeignKey('patients.id'), primary_key=True),
    Column('medication_id', Integer, ForeignKey('medications.id'), primary_key=True)
)

class Doctor(Base):
    __tablename__ = 'doctors'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    specialty = Column(String(50))

    # Quan hệ 1-N: Một Bác sĩ có nhiều Bệnh nhân
    # 'patients' là thuộc tính liên kết trên Doctor, trỏ đến danh sách các Patient
    # back_populates='doctor' chỉ định thuộc tính đối ứng trên Patient
    patients = relationship('Patient', back_populates='doctor')

    def __repr__(self):
        return f"<Doctor(id={self.id}, name='{self.name}', specialty='{self.specialty}')>"

class Patient(Base):
    __tablename__ = 'patients'

    id = Column(Integer, primary_key=True)
    patient_code = Column(String(20), unique=True, nullable=False)
    
    # Khóa ngoại: Bệnh nhân thuộc sự quản lý của Một Bác sĩ duy nhất
    # doctor_id trỏ tới doctors.id
    doctor_id = Column(Integer, ForeignKey('doctors.id'))

    # Quan hệ N-1: Nhiều Bệnh nhân thuộc về Một Bác sĩ
    # 'doctor' là thuộc tính liên kết trên Patient, trỏ đến đối tượng Doctor
    # back_populates='patients' chỉ định thuộc tính đối ứng trên Doctor
    doctor = relationship('Doctor', back_populates='patients')

    # Quan hệ 1-1: Một Bệnh nhân sở hữu Một Sổ bảo hiểm y tế chi tiết duy nhất
    # 'insurance' là thuộc tính liên kết trên Patient, trỏ đến đối tượng Insurance
    # uselist=False chỉ định rằng mối quan hệ này sẽ trả về một đối tượng duy nhất chứ không phải một danh sách
    # back_populates='patient' chỉ định thuộc tính đối ứng trên Insurance
    insurance = relationship('Insurance', back_populates='patient', uselist=False)

    # Quan hệ N-N: Bệnh nhân được kê và sử dụng Nhiều Loại thuốc điều trị
    # 'medications' là thuộc tính liên kết trên Patient, trỏ đến danh sách các Medication
    # secondary=patient_medication chỉ định bảng trung gian cho quan hệ N-N
    # back_populates='patients' chỉ định thuộc tính đối ứng trên Medication
    medications = relationship('Medication', secondary=patient_medication, back_populates='patients')

    def __repr__(self):
        return f"<Patient(id={self.id}, patient_code='{self.patient_code}', doctor_id={self.doctor_id})>"

class Insurance(Base):
    __tablename__ = 'insurances'

    id = Column(Integer, primary_key=True)
    insurance_number = Column(String(50), nullable=False)
    expiry_date = Column(Date)

    # Khóa ngoại và ràng buộc duy nhất: patient_id trỏ tới patients.id
    # unique=True đảm bảo mỗi bệnh nhân chỉ có 1 thẻ bảo hiểm (quan hệ 1-1)
    patient_id = Column(Integer, ForeignKey('patients.id'), unique=True, nullable=False)

    # Quan hệ 1-1: Tương ứng với Một Bệnh nhân
    # 'patient' là thuộc tính liên kết trên Insurance, trỏ đến đối tượng Patient
    # back_populates='insurance' chỉ định thuộc tính đối ứng trên Patient
    patient = relationship('Patient', back_populates='insurance')

    def __repr__(self):
        return f"<Insurance(id={self.id}, insurance_number='{self.insurance_number}', patient_id={self.patient_id})>"

class Medication(Base):
    __tablename__ = 'medications'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)

    # Quan hệ N-N: Một Loại thuốc có thể được kê cho Nhiều Bệnh nhân khác nhau
    # 'patients' là thuộc tính liên kết trên Medication, trỏ đến danh sách các Patient
    # secondary=patient_medication chỉ định bảng trung gian cho quan hệ N-N
    # back_populates='medications' chỉ định thuộc tính đối ứng trên Patient
    patients = relationship('Patient', secondary=patient_medication, back_populates='medications')

    def __repr__(self):
        return f"<Medication(id={self.id}, name='{self.name}')>"

# Ví dụ về cách tạo engine và các bảng (không bắt buộc trong yêu cầu chính, nhưng hữu ích để kiểm tra)
# if __name__ == '__main__':
#     # Cấu hình kết nối tới MySQL
#     # Thay đổi thông tin kết nối cho phù hợp với môi trường của bạn
#     DATABASE_URL = "mysql+pymysql://root:password@localhost/hospital_ehr"
#     engine = create_engine(DATABASE_URL)
# 
#     # Tạo tất cả các bảng được định nghĩa trong Base.metadata
#     Base.metadata.create_all(engine)
#     metadata.create_all(engine) # Tạo bảng patient_medication
#     print("Database tables created successfully!")
# 
#     Session = sessionmaker(bind=engine)
#     session = Session()
# 
#     # Thêm dữ liệu mẫu để kiểm tra
#     # doctor1 = Doctor(name="Dr. Alice", specialty="Nội khoa")
#     # patient1 = Patient(patient_code="PAT001", doctor=doctor1)
#     # insurance1 = Insurance(insurance_number="INS12345", expiry_date=date(2025, 12, 31), patient=patient1)
#     # medication1 = Medication(name="Paracetamol")
#     # medication2 = Medication(name="Amoxicillin")
# 
#     # patient1.medications.append(medication1)
#     # patient1.medications.append(medication2)
# 
#     # session.add_all([doctor1, patient1, insurance1, medication1, medication2])
#     # session.commit()
# 
#     # print("Data added successfully!")
# 
#     # # Truy vấn để kiểm tra
#     # retrieved_doctor = session.query(Doctor).first()
#     # print(retrieved_doctor.patients)
#     # retrieved_patient = session.query(Patient).filter_by(patient_code="PAT001").first()
#     # print(retrieved_patient.doctor)
#     # print(retrieved_patient.insurance)
#     # print(retrieved_patient.medications)
#     # retrieved_medication = session.query(Medication).filter_by(name="Paracetamol").first()
#     # print(retrieved_medication.patients)
# 
#     # session.close()
