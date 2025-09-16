from pathlib import Path
import pandas as pd

from src.ingestion.load_excel import load_profiles
from src.transformations.profiles import clean_profiles
from src.recommendation.engine import JobSpec, top_n_candidates


def export():
    data_path = Path("Data/Talent Profiles.xlsx")
    out_dir = Path("Data/recommendations")
    out_dir.mkdir(parents=True, exist_ok=True)

    df = clean_profiles(load_profiles(data_path))

    jobs = [
        (
            'video_editor_asia',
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
            'imjennim_producer_editor',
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
            'aliabdaal_coo',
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

    outputs = []
    for slug, spec in jobs:
        recs = top_n_candidates(df, spec, n=10)
        out_path = out_dir / f"{slug}.csv"
        recs.to_csv(out_path, index=False)
        outputs.append(out_path)

    return outputs


if __name__ == "__main__":
    paths = export()
    for p in paths:
        print(p)


