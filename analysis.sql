INSTALL parquet; LOAD parquet;
CREATE OR REPLACE VIEW profiles AS
SELECT *
FROM read_parquet('data/clean/profiles.parquet');

-- Example analyses (adjust per PDF):
SELECT COUNT(*) AS total_profiles FROM profiles;

SELECT UNNEST(skills_list) AS skill, COUNT(*) AS num_professionals
FROM profiles
GROUP BY 1
ORDER BY 2 DESC;

SELECT location, AVG(years_experience) AS avg_years, COUNT(*) AS n
FROM profiles
GROUP BY 1
ORDER BY n DESC;