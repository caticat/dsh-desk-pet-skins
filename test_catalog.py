import os, json, tempfile, unittest, time
from pathlib import Path
from PIL import Image
import catalog

class Review(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        def cleanup():
            for _ in range(20):
                try:
                    self.dir.cleanup()
                    return
                except PermissionError:
                    time.sleep(.1)
            self.dir.cleanup()
        self.addCleanup(cleanup)
        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        os.chdir(self.dir.name)
        catalog.git('init','-q')
        catalog.git('config','user.name','Test')
        catalog.git('config','user.email','test@example.invalid')
        self.base = self.commit()
        self.folder = Path('demo')
        self.folder.mkdir()
        self.meta = dict(id='demo',version='1.0.0',github='alice',author='Test',license='CC0',
            rightsConfirmed=True,category='animal',tags=['sample'],name=dict(zh='示例',en='Example'),
            description=dict(zh='示例',en='Sample'),poses={k:'art.png' for k in catalog.BASE})
        Image.new('RGBA',(64,64),'blue').save(self.folder/'art.png')
        self.first = self.save()
    def test_id_race(self):
        catalog.git('checkout','-qb','another',self.base)
        self.folder.mkdir()
        Image.new('RGBA',(64,64),'green').save(self.folder/'art.png')
        self.meta['version']='2.0.0'
        with self.assertRaisesRegex(ValueError,'ID already exists'):
            catalog.review(self.first,self.save(),'alice',Path('review'))
    def test_pressure_preview(self):
        result = catalog.inspect(self.first, 'demo')
        self.assertTrue(any('working-stressed matches' in line for line in result[-1]))
        Image.new('RGBA',(64,64),'red').save(self.folder/'rush.png')
        self.meta['poses']['working-stressed'] = dict(body='art.png',fxL='rush.png')
        result = catalog.inspect(self.save(), 'demo')
        self.assertFalse(any('working-stressed matches' in line for line in result[-1]))

    def test_effect(self):
        self.meta['motion']={'effects':{'reading':'heart'}}
        catalog.review(self.base,self.save(),'alice',Path('review'))
        self.meta['motion']['effects']['reading']='unrecognized'
        with self.assertRaisesRegex(ValueError,'Invalid effect'):
            catalog.review(self.base,self.save(),'alice',Path('review'))
    def test_flight(self):
        self.meta['poses']['falling'] = 'art.png'
        catalog.review(self.base,self.save(),'alice',Path('review'))
        with Image.open('review/demo-16.png') as sheet:
            self.assertEqual(sheet.size,(640,900))
    def commit(self):
        catalog.git('add','-A','--','.',':!review')
        catalog.git('commit','-qm','test','--allow-empty')
        return catalog.git('rev-parse','HEAD').decode().strip()
    def save(self):
        (self.folder/'manifest.json').write_text(json.dumps(self.meta))
        return self.commit()
    def test_publish(self):
        catalog.review(self.base,self.first,'Alice',Path('.github'))
        Path('previews').mkdir()
        catalog.publish()
        entry = json.loads(Path('catalog.json').read_bytes())['skins'][0]
        self.assertEqual(entry['revision'],self.first)
        self.assertTrue(Path('previews/demo-16.png').exists())
        self.assertTrue(Path('previews/demo-poses.gif').exists())
        self.assertTrue(Path('.github/alignment.txt').exists())
    def test_sequence(self):
        seq = {'start':['thinking'],'fps':4}
        self.meta['motion'] = {'sequences':{'reading':seq}}
        catalog.review(self.base,self.save(),'alice',Path('review'))
        seq['loop'] = ['missing']
        with self.assertRaisesRegex(ValueError,'timeline'):
            catalog.review(self.base,self.save(),'alice',Path('review'))
    def test_updates(self):
        self.meta['author'] = 'New'
        with self.assertRaisesRegex(ValueError,'Increase version'):
            catalog.review(self.first,self.save(),'alice',Path('review'))
        self.meta['version'] = '1.0.1'
        self.meta['github'] = 'bob'
        with self.assertRaisesRegex(ValueError,'original author'):
            catalog.review(self.first,self.save(),'bob',Path('review'))
        self.meta['github'] = 'alice'
        catalog.review(self.first,self.save(),'alice',Path('review'))
    def test_speech(self):
        self.meta['speech'] = {'zh':{'hello':['嗨','你好']}, 'en':{'petted':'Hi'}}
        catalog.review(self.base,self.save(),'alice',Path('review'))
        self.assertEqual(json.loads(Path('review/speech.json').read_bytes()),self.meta['speech'])
        for lines in [{'unknown':'a'}, {'hello':'x'*33}, {'hello':'😀'*17}, {'hello':4},{'hello':['x']*6}]:
            self.meta['speech'] = {'en':lines}
            with self.assertRaisesRegex(ValueError,'speech'):
                catalog.review(self.base,self.save(),'alice',Path('review'))
    def test_bindings(self):
        self.meta['motion'] = {'bindings':{'celebrating':'waiting'}}
        catalog.review(self.base,self.save(),'alice',Path('review'))
        self.meta['motion']['bindings']['celebrating'] = 'unknown'
        with self.assertRaisesRegex(ValueError,'binding'):
            catalog.review(self.base,self.save(),'alice',Path('review'))
    def test_owner(self):
        with self.assertRaisesRegex(ValueError,'PR author'):
            catalog.review(self.base,self.first,'bob',Path('review'))
    def test_extras(self):
        (self.folder/'code.js').write_text('bad')
        with self.assertRaisesRegex(ValueError,'Unexpected path'):
            catalog.review(self.base,self.commit(),'alice',Path('review'))
    def test_missing(self):
        self.meta['poses'].pop('waiting')
        with self.assertRaisesRegex(ValueError,'9 base'):
            catalog.review(self.base,self.save(),'alice',Path('review'))
    def test_license(self):
        self.meta['rightsConfirmed'] = False
        with self.assertRaisesRegex(ValueError,'redistribution'):
            catalog.review(self.base,self.save(),'alice',Path('review'))
    def test_mismatch(self):
        Image.new('RGBA',(32,32),'red').save(self.folder/'cry.png')
        self.meta['poses']['error'] = 'cry.png'
        with self.assertRaisesRegex(ValueError,'Mismatched'):
            catalog.review(self.base,self.save(),'alice',Path('review'))

if __name__ == '__main__':
    unittest.main()
