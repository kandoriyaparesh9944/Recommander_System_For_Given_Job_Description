import pandera as pa
from pandera import Column, DataFrameSchema, Check

profile_schema = DataFrameSchema({
  "id": Column(pa.Int64, nullable=True),
  "full_name": Column(pa.String, nullable=False, checks=Check.str_length(min_value=1)),
  "email": Column(pa.String, nullable=False, checks=Check.str_matches(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")),
  "phone": Column(pa.String, nullable=True),
  "location": Column(pa.String, nullable=True),
  "years_experience": Column(pa.Float64, nullable=True, checks=Check.ge(0)),
  "skills": Column(pa.String, nullable=True),
  "last_updated": Column(pa.DateTime, nullable=True),
})