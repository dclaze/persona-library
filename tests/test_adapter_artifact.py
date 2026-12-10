import hashlib
import json
import struct
import unittest
from pathlib import Path

ROOT=Path(__file__).parents[1]/'models'/'synthetic-adapter'
class AdapterArtifactTests(unittest.TestCase):
    def test_adapter_is_exactly_the_synthetic_release(self):
        config=json.loads((ROOT/'adapter_config.json').read_text())
        self.assertEqual(set(config),{'fine_tune_type','num_layers','lora_parameters'})
        self.assertEqual(config['fine_tune_type'],'lora')
        self.assertEqual(config['num_layers'],4)
        self.assertEqual(config['lora_parameters']['rank'],8)
        data=(ROOT/'adapters.safetensors').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),'36320f39e356a61121d52ad68383c162078c823d12edd2a9b6d00943ead1c6f1')
        header_size=struct.unpack('<Q',data[:8])[0]
        self.assertLess(header_size,100000)
        header=json.loads(data[8:8+header_size])
        self.assertIsNone(header.get('__metadata__'))
        tensors=[key for key in header if key != '__metadata__']
        self.assertEqual(len(tensors),56)
        self.assertTrue(all('lora_' in key for key in tensors))
if __name__=='__main__': unittest.main()
