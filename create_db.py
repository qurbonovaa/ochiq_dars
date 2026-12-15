from sqlalchemy import create_engine, ForeignKey, String, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session


class Base(DeclarativeBase):
    pass


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(100))

    courses: Mapped[list["Course"]] = relationship(
        back_populates="teacher",
        cascade="all, delete-orphan",
    )


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))

    teacher: Mapped["Teacher"] = relationship(back_populates="courses")


# SQLite bazasini yaratish va ulanish
engine = create_engine("sqlite:///university_orm.db", echo=True)
Base.metadata.create_all(engine)

with Session(engine) as session:
    # 1. 2 ta o'qituvchi va 4 ta kurs qo'shish (CREATE)
    t1 = Teacher(
        full_name="Akmal Qurbonov",
        courses=[
            Course(title="Ma'lumotlar bazasi"),
            Course(title="Python dasturlash"),
        ],
    )
    t2 = Teacher(
        full_name="Jo'rabek Oblayev",
        courses=[
            Course(title="Kompyuter tarmoqlari"),
            Course(title="Kiberxavfsizlik asoslari"),
        ],
    )
    session.add_all([t1, t2])
    session.commit()

    # 2. Barcha kurslarni ro'yxat qilib chiqarish (READ)
    print("\n--- Barcha kurslar ---")
    for course in session.scalars(select(Course)).all():
        print(f"{course.id}. {course.title} — O'qituvchi: {course.teacher.full_name}")

    # 3. Bitta kursning nomini o'zgartirish (UPDATE)
    course_to_update = session.scalars(
        select(Course).where(Course.title == "Ma'lumotlar bazasi")
    ).first()
    if course_to_update:
        course_to_update.title = "SQLAlchemy va ORM texnologiyalari"
        session.commit()

    # 4. Bitta kursni o'chirish (DELETE)
    course_to_delete = session.scalars(
        select(Course).where(Course.title == "Kiberxavfsizlik asoslari")
    ).first()
    if course_to_delete:
        session.delete(course_to_delete)
        session.commit()

    print("\n--- Yakuniy holat ---")
    for course in session.scalars(select(Course)).all():
        print(f"{course.id}. {course.title} — O'qituvchi: {course.teacher.full_name}")
