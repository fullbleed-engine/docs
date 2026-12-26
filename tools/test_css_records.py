"""Check exact CSS record reuse, changed content and broken references."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from prepare_css_corpus_site import read_record, share_records


class SharedRecords(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.prior = Path(tmp.name) / '1.0.0'
        self.current = self.prior.with_name('1.0.1')
        self.prior.mkdir()
        self.current.mkdir()
        self.index = {
            'schema': 'fullbleed.css-explorer.v1',
            'version': self.prior.name,
            'fixtures': [{'key': 'sample/print', 'differencePercent': 0}],
        }
        self.new = {**self.index, 'version': self.current.name}
        self.write(self.prior / 'index.json', self.index)

    def write(self, path, obj):
        path.write_text(json.dumps(obj), encoding='utf-8')

    def share(self, obj, name='index.json'):
        data = share_records(self.current, self.prior.name, name, obj)
        self.write(self.current / name, data)
        return data

    def test_indexes_keep_their_own_version(self):
        packed = self.share(self.new)
        self.assertEqual(packed['schema'], 'fullbleed.css-explorer.v2')
        self.assertEqual(packed['fixtures']['$record'], self.prior.name)
        loaded = read_record(self.current / 'index.json')
        self.assertEqual(loaded['fixtures'], self.new['fixtures'])
        self.assertEqual(loaded['version'], self.current.name)
        self.assertEqual(read_record(self.prior / 'index.json'), self.index)

    def test_changes_keep_local_values(self):
        for value in (False, 0.01, 12):
            new = {**self.new, 'fixtures': [{'key': 'sample/print', 'differencePercent': value}]}
            self.assertEqual(self.share(new), new)

    def test_manifest_maps_are_checked_separately(self):
        name = 'site-manifest.json'
        previous = {'schema': 'fullbleed.css-explorer-build.v1',
                    'sharedImages': {'x': 'old'}, 'sharedFiles': {'y': 'same'}}
        self.write(self.prior / name, previous)
        new = {**previous, 'sharedImages': {'x': 'new'}}
        packed = self.share(new, name)
        self.assertEqual(packed['sharedImages'], new['sharedImages'])
        self.assertIn('$record', packed['sharedFiles'])
        actual = read_record(self.current / name)
        for field in ('sharedImages', 'sharedFiles'):
            self.assertEqual(actual[field], new[field])

    def test_changed_source_bytes_are_rejected(self):
        self.share(self.new)
        with (self.prior / 'index.json').open('ab') as stream:
            stream.write(b'\n')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            read_record(self.current / 'index.json')

    def test_invalid_source_is_rejected(self):
        for version in ('../1.0.0', self.current.name, '1x0x0', '/1.0.0'):
            with self.assertRaises(ValueError):
                share_records(self.current, version, 'index.json', self.new)
        self.write(self.prior / 'index.json', self.new)
        with self.assertRaisesRegex(ValueError, 'version'):
            self.share(self.new)
        self.write(self.prior / 'index.json', {**self.index, 'schema': 'fullbleed.css-explorer.v2'})
        with self.assertRaisesRegex(ValueError, 'complete'):
            self.share(self.new)


if __name__ == '__main__':
    unittest.main()
