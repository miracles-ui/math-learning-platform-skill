#!/usr/bin/env python3
"""Read-only curriculum consistency audit. It does not verify textbook facts."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def audit(curriculum, provenance):
    errors, warnings = [], []
    topics = curriculum if isinstance(curriculum, list) else curriculum.get('topics', [])
    if not isinstance(topics, list) or not topics:
        return {'structure_only': True, 'errors': ['curriculum must contain a non-empty topics list'], 'warnings': []}
    ids = [t.get('id') for t in topics if isinstance(t, dict)]
    duplicates = [key for key, count in Counter(ids).items() if count > 1]
    if duplicates:
        errors.append(f'duplicate topic IDs: {duplicates}')
    if len(ids) != len(topics) or any(not isinstance(key, str) or not key.strip() for key in ids):
        errors.append('every topic must be an object with a non-empty string ID')
    by_id = {t['id']: t for t in topics if isinstance(t, dict) and isinstance(t.get('id'), str)}
    sources = {s['id'] for s in provenance.get('sources', []) if isinstance(s, dict) and isinstance(s.get('id'), str)}
    coverage = provenance.get('sectionCoverage', {})
    if not isinstance(coverage, dict):
        errors.append('sectionCoverage must be an object keyed by course ID')
        coverage = {}
    coverage = dict(coverage)
    for track, keys in {
        'sh7': ['shNumberedSectionCoverage'],
        'cn7': ['pepSectionCoverage', 'pepNumberedLeafCoverage'],
        'stage9': ['stage9SectionCoverage'],
    }.items():
        if track not in coverage:
            for key in keys:
                if key in provenance:
                    coverage[track] = provenance[key]
                    break
    section_maps = {}
    for track, rows in coverage.items():
        section_maps[track] = {}
        if not isinstance(rows, list):
            errors.append(f'{track}: coverage must be a list')
            continue
        for row in rows:
            if not isinstance(row, dict):
                errors.append(f'{track}: non-object coverage row')
                continue
            sections = [row['section']] if 'section' in row else row.get('sections', [])
            if not isinstance(sections, list) or not sections:
                errors.append(f'{track}: coverage row has no section identifier')
                continue
            for section in sections:
                if not isinstance(section, str) or not section:
                    errors.append(f'{track}: section identifier must be a non-empty string')
                    continue
                if section in section_maps[track]:
                    errors.append(f'{track}: duplicate section {section}')
                section_maps[track][section] = row
            topic_ids = row.get('topicIds', [])
            if not isinstance(topic_ids, list) or not topic_ids:
                errors.append(f'{track}/{sections}: no topic mapping; report this coverage gap')
                continue
            for topic_id in topic_ids:
                topic = by_id.get(topic_id)
                if topic is None:
                    errors.append(f'{track}/{sections}: unknown topic {topic_id}')
                    continue
                mapping = topic.get('mapping', {}).get(track, {})
                if track not in topic.get('tracks', []) or not any(sec in mapping.get('sections', []) for sec in sections):
                    errors.append(f'{track}/{sections}: reverse mapping missing for {topic_id}')
    counts = {}
    allowed_scopes = {'textbook', 'optional', 'prerequisite', 'extension', 'cross-topic'}
    for topic_id, topic in by_id.items():
        tracks = topic.get('tracks', [])
        if not isinstance(tracks, list) or not tracks or any(not isinstance(t, str) for t in tracks):
            errors.append(f'{topic_id}: tracks must be a non-empty string list')
            continue
        if len(set(tracks)) != len(tracks):
            errors.append(f'{topic_id}: duplicate course association')
        for track in tracks:
            mapping = topic.get('mapping', {}).get(track)
            if not isinstance(mapping, dict):
                errors.append(f'{topic_id}/{track}: missing mapping')
                continue
            scope = mapping.get('scope')
            counts.setdefault(track, Counter())[scope or 'missing'] += 1
            if scope not in allowed_scopes:
                errors.append(f'{topic_id}/{track}: invalid scope {scope!r}')
            sections = mapping.get('sections', [])
            if not isinstance(sections, list):
                errors.append(f'{topic_id}/{track}: sections must be a list')
                continue
            if scope in {'textbook', 'optional'} and not sections:
                errors.append(f'{topic_id}/{track}: formal topic has no section mapping')
            if scope in {'textbook', 'optional'} and not mapping.get('sourceIds'):
                warnings.append(f'{topic_id}/{track}: add explicit source IDs')
            for source_id in mapping.get('sourceIds', []):
                if source_id not in sources:
                    errors.append(f'{topic_id}/{track}: unknown source {source_id}')
            for section in sections:
                row = section_maps.get(track, {}).get(section)
                if row is None:
                    errors.append(f'{topic_id}/{track}: section {section} absent from coverage table')
                elif topic_id not in row.get('topicIds', []):
                    errors.append(f'{topic_id}/{track}/{section}: forward mapping missing from table')
            if scope == 'textbook' and mapping.get('optionalSections'):
                warnings.append(f'{topic_id}/{track}: required and optional objectives share one concept; check mastery gates')
    return {
        'structure_only': True,
        'unique_topic_count': len(by_id),
        'course_counts': {track: dict(sorted(values.items())) for track, values in sorted(counts.items())},
        'numbered_sections': {track: len(rows) for track, rows in sorted(section_maps.items())},
        'errors': errors,
        'warnings': warnings,
        'limit': 'Passing checks establishes structural consistency only, not textbook accuracy, question coverage, or learning effectiveness.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--curriculum', required=True, type=Path)
    parser.add_argument('--sources', required=True, type=Path)
    args = parser.parse_args()
    try:
        curriculum = json.loads(args.curriculum.read_text(encoding='utf-8'))
        provenance = json.loads(args.sources.read_text(encoding='utf-8'))
        if not isinstance(curriculum, (dict, list)) or not isinstance(provenance, dict):
            raise ValueError('curriculum must be an object/list and sources must be an object')
        report = audit(curriculum, provenance)
    except (OSError, ValueError, TypeError) as error:
        print(json.dumps({'input_error': str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
