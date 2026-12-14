import unittest
from origin import Agent, run

class OriginTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertEqual(run(),run())
    def test_learning(self):
        for seed in range(10):
            for result in run(seed).values():
                self.assertEqual(result,{'berry':'eat','pebble':'inspect','cactus':'avoid'})
    def test_bounded_memory(self):
        a=Agent('Adam',1)
        for _ in range(1000): a.learn((1,0),0,2,'experience')
        self.assertEqual(len(a.memory),256)
    def test_budget(self):
        with self.assertRaises(ValueError): run(1,100001)

if __name__=='__main__': unittest.main()
