import unittest


def run_all_tests():
    """运行所有单元测试"""
    test_loader = unittest.TestLoader()
    test_suite = test_loader.discover('core/tests', pattern='test_*.py')
    
    test_runner = unittest.TextTestRunner(verbosity=2)
    result = test_runner.run(test_suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)
