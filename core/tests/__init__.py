"""单元测试模块"""

import unittest


def run_all_tests():
    """运行所有单元测试"""
    test_loader = unittest.TestLoader()
    test_suite = test_loader.discover('.', pattern='test_*.py')
    test_runner = unittest.TextTestRunner(verbosity=2)
    test_runner.run(test_suite)


if __name__ == '__main__':
    run_all_tests()