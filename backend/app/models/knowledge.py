from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class ProbabilityClass(Base):
    __tablename__ = "klass_veroyatnosti"

    id: Mapped[int] = mapped_column("identifikator", Integer, primary_key=True)
    name: Mapped[str] = mapped_column("nazvanie", String(100), unique=True, nullable=False)

    feature_links: Mapped[list["ClassFeatureLink"]] = relationship(
        back_populates="probability_class",
        cascade="all, delete-orphan",
    )


class Feature(Base):
    __tablename__ = "priznak"

    id: Mapped[int] = mapped_column("identifikator", Integer, primary_key=True)
    name: Mapped[str] = mapped_column("nazvanie", String(100), unique=True, nullable=False)
    feature_type: Mapped[str] = mapped_column("tip_priznaka", String(30), nullable=False)

    possible_values: Mapped[list["FeaturePossibleValue"]] = relationship(
        back_populates="feature",
        cascade="all, delete-orphan",
    )
    class_links: Mapped[list["ClassFeatureLink"]] = relationship(
        back_populates="feature",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint("tip_priznaka in ('целочисленный', 'перечислимый')", name="ck_tip_priznaka"),
    )


class FeaturePossibleValue(Base):
    __tablename__ = "vozmozhnoe_znachenie_priznaka"

    id: Mapped[int] = mapped_column("identifikator", Integer, primary_key=True)
    feature_id: Mapped[int] = mapped_column("priznak_id", ForeignKey("priznak.identifikator"), nullable=False)
    min_numeric: Mapped[int | None] = mapped_column("minimum_chislovoy", Integer)
    max_numeric: Mapped[int | None] = mapped_column("maksimum_chislovoy", Integer)
    enum_value: Mapped[str | None] = mapped_column("perechislimoe_znachenie", String(100))

    feature: Mapped[Feature] = relationship(back_populates="possible_values")
    class_values: Mapped[list["ClassFeatureValue"]] = relationship(
        back_populates="possible_value",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint(
            "(minimum_chislovoy is not null and maksimum_chislovoy is not null and perechislimoe_znachenie is null) "
            "or (minimum_chislovoy is null and maksimum_chislovoy is null and perechislimoe_znachenie is not null)",
            name="ck_possible_value_shape",
        ),
        UniqueConstraint("priznak_id", "minimum_chislovoy", "maksimum_chislovoy", name="uq_numeric_possible_value"),
        UniqueConstraint("priznak_id", "perechislimoe_znachenie", name="uq_enum_possible_value"),
    )


class ClassFeatureLink(Base):
    __tablename__ = "svyaz_klass_priznak"

    id: Mapped[int] = mapped_column("identifikator", Integer, primary_key=True)
    class_id: Mapped[int] = mapped_column("klass_id", ForeignKey("klass_veroyatnosti.identifikator"), nullable=False)
    feature_id: Mapped[int] = mapped_column("priznak_id", ForeignKey("priznak.identifikator"), nullable=False)

    probability_class: Mapped[ProbabilityClass] = relationship(back_populates="feature_links")
    feature: Mapped[Feature] = relationship(back_populates="class_links")
    values: Mapped[list["ClassFeatureValue"]] = relationship(
        back_populates="class_feature_link",
        cascade="all, delete-orphan",
    )

    __table_args__ = (UniqueConstraint("klass_id", "priznak_id", name="uq_class_feature_link"),)


class ClassFeatureValue(Base):
    __tablename__ = "znachenie_priznaka_klassa"

    id: Mapped[int] = mapped_column("identifikator", Integer, primary_key=True)
    link_id: Mapped[int] = mapped_column("svyaz_id", ForeignKey("svyaz_klass_priznak.identifikator"), nullable=False)
    possible_value_id: Mapped[int] = mapped_column(
        "vozmozhnoe_znachenie_id",
        ForeignKey("vozmozhnoe_znachenie_priznaka.identifikator"),
        nullable=False,
    )

    class_feature_link: Mapped[ClassFeatureLink] = relationship(back_populates="values")
    possible_value: Mapped[FeaturePossibleValue] = relationship(back_populates="class_values")

    __table_args__ = (UniqueConstraint("svyaz_id", "vozmozhnoe_znachenie_id", name="uq_class_feature_value"),)

