import unittest

from auscash import constants
from auscash.blockchain import Blockchain


class TestAustraliaCashDifficulty(unittest.TestCase):

    def setUp(self):
        constants.set_mainnet()
        self.chain = object.__new__(Blockchain)
        self.headers = {}
        self.chain.read_header = lambda height: self.headers.get(height)
        self.bits = 0x1e0ffff0
        self.target = Blockchain.bits_to_target(self.bits)

    def tearDown(self):
        constants.set_mainnet()

    def test_legacy_retarget_occurs_every_288_blocks(self):
        self.headers[287] = {'bits': self.bits, 'timestamp': 50000}
        self.headers[0] = {'timestamp': 28400}
        target = self.chain.get_target_for_height(288)
        self.assertEqual(self.target // 2, target)

    def test_no_legacy_retarget_between_boundaries(self):
        self.headers[286] = {'bits': self.bits, 'timestamp': 50000}
        self.assertEqual(self.target, self.chain.get_target_for_height(287))

    def test_new_averaging_algorithm_starts_at_720000(self):
        for height in range(719982, 720000):
            self.headers[height] = {
                'bits': self.bits,
                'timestamp': height * 60,
            }
        self.chain.get_median_time_past = lambda height, headers_cache=None: height * 60
        target = self.chain.get_target_for_height(720000)
        averaging_timespan = 17 * 60
        self.assertEqual((self.target // averaging_timespan) * averaging_timespan, target)


if __name__ == '__main__':
    unittest.main()
