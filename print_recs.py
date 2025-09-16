from pathlib import Path
import pandas as pd

from src.ingestion.load_excel import load_profiles
from src.transformations.profiles import clean_profiles
from src.recommendation.engine import JobSpec, top_n_candidates


def main():
    data_path = Path("Data/Talent Profiles.xlsx")
    df = clean_profiles(load_profiles(data_path))

    jobs = [
        (
            'Channel UCi2qHfRMVEI_yHH90gZBevQ - Video Editor',
            JobSpec(
                title='Video Editor (Adobe Premiere Pro)',
                description=('Edit content for Entertainment/Lifestyle & Vlogs. Short and long form. '
                             'Open to all locations, historically hires in Asia.'),
                required_skills=['Splice & Dice', 'Rough Cut & Sequencing', '2D Animation'],
                preferred_locations=['asia'],
                categories=['Entertainment', 'Lifestyle & Vlogs'],
            )
        ),
        (
            'imjennim - Producer/Video Editor',
            JobSpec(
                title='Producer / Video Editor (NY preferred or US remote)',
                description=('Entertainment/Education/Food & Cooking. Deep experience in TikTok. '
                             'Female preferred (not required).'),
                required_skills=['Storyboarding', 'Sound Designing', 'Rough Cut & Sequencing', 'Filming'],
                preferred_locations=['new york', 'united states', 'us', 'usa'],
                categories=['Entertainment', 'Education', 'Food & Cooking'],
            )
        ),
        (
            'Ali Abdaal - Chief Operating Officer',
            JobSpec(
                title='Chief Operating Officer',
                description=('Run channel in productivity. Welcome Strategy & Consulting, Biz Ops/Dev. '
                             'High energy and passion for educational content. Budget open.'),
                required_skills=['Strategy', 'Operations', 'Project management', 'Growth & Strategy'],
                preferred_locations=[],
                categories=['Education'],
            )
        ),
    ]

    for title, spec in jobs:
        print('\n' + '='*88)
        print(title)
        print('='*88)
        recs = top_n_candidates(df, spec, n=10)
        cols_pref = [
            'First Name','Last Name','full_name','City','Country','Job Types','Skills','Content Verticals','rec_score'
        ]
        cols = [c for c in cols_pref if c in recs.columns]
        print(recs[cols].to_string(index=False))


if __name__ == '__main__':
    main()


