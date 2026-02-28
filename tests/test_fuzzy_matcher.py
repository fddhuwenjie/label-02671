"""
模糊匹配器单元测试
"""
import pytest
from app.core.fuzzy_matcher import FuzzyMatcher


class TestFuzzyMatcher:
    """模糊匹配器测试类"""
    
    @pytest.fixture
    def matcher(self):
        return FuzzyMatcher(threshold=0.8)
    
    @pytest.fixture
    def strict_matcher(self):
        return FuzzyMatcher(threshold=0.95)
    
    def test_exact_match(self, matcher):
        """测试精确匹配"""
        signatures = [
            {'name': 'test_rule', 'meta': {'function': 'mbedtls_ssl_init', 'library': 'mbedtls'}}
        ]
        tokens = ['mbedtls_ssl_init', 'other_func']
        
        matches = matcher.match(tokens, signatures)
        assert len(matches) == 1
        assert matches[0]['matched_token'] == 'mbedtls_ssl_init'
        assert matches[0]['score'] == 1.0
    
    def test_fuzzy_match(self, matcher):
        """测试模糊匹配"""
        signatures = [
            {'name': 'test_rule', 'meta': {'function': 'mbedtls_ssl_init', 'library': 'mbedtls'}}
        ]
        # 略有不同的token
        tokens = ['mbedtls_ssl_initialize']
        
        matches = matcher.match(tokens, signatures)
        # 根据阈值可能匹配或不匹配
        if matches:
            assert matches[0]['score'] >= 0.8
    
    def test_no_match_below_threshold(self, strict_matcher):
        """测试低于阈值不匹配"""
        signatures = [
            {'name': 'test_rule', 'meta': {'function': 'mbedtls_ssl_init', 'library': 'mbedtls'}}
        ]
        tokens = ['completely_different_function']
        
        matches = strict_matcher.match(tokens, signatures)
        assert len(matches) == 0
    
    def test_multiple_signatures(self, matcher):
        """测试多个签名匹配"""
        signatures = [
            {'name': 'rule1', 'meta': {'function': 'func_a', 'library': 'lib1'}},
            {'name': 'rule2', 'meta': {'function': 'func_b', 'library': 'lib2'}},
            {'name': 'rule3', 'meta': {'function': 'func_c', 'library': 'lib3'}},
        ]
        tokens = ['func_a', 'func_c', 'other']
        
        matches = matcher.match(tokens, signatures)
        matched_funcs = [m['signature']['meta']['function'] for m in matches]
        assert 'func_a' in matched_funcs
        assert 'func_c' in matched_funcs
    
    def test_empty_tokens(self, matcher):
        """测试空token列表"""
        signatures = [
            {'name': 'test_rule', 'meta': {'function': 'test_func', 'library': 'test'}}
        ]
        matches = matcher.match([], signatures)
        assert matches == []
    
    def test_empty_signatures(self, matcher):
        """测试空签名列表"""
        tokens = ['some_func', 'other_func']
        matches = matcher.match(tokens, [])
        assert matches == []
    
    def test_threshold_boundary(self):
        """测试阈值边界"""
        matcher_low = FuzzyMatcher(threshold=0.5)
        matcher_high = FuzzyMatcher(threshold=0.99)
        
        signatures = [
            {'name': 'test', 'meta': {'function': 'test_function', 'library': 'test'}}
        ]
        tokens = ['test_func']
        
        matches_low = matcher_low.match(tokens, signatures)
        matches_high = matcher_high.match(tokens, signatures)
        
        # 低阈值应该更容易匹配
        assert len(matches_low) >= len(matches_high)
    
    def test_case_sensitivity(self, matcher):
        """测试大小写敏感性"""
        signatures = [
            {'name': 'test', 'meta': {'function': 'TestFunction', 'library': 'test'}}
        ]
        tokens = ['testfunction', 'TESTFUNCTION', 'TestFunction']
        
        matches = matcher.match(tokens, signatures)
        # 至少精确匹配应该成功
        exact_matches = [m for m in matches if m['matched_token'] == 'TestFunction']
        assert len(exact_matches) >= 1
    
    def test_library_prefix_match(self, matcher):
        """测试库前缀匹配"""
        signatures = [
            {'name': 'ssl_rule', 'meta': {'function': 'mbedtls_ssl_init', 'library': 'mbedtls'}},
            {'name': 'mpi_rule', 'meta': {'function': 'mbedtls_mpi_init', 'library': 'mbedtls'}},
        ]
        tokens = ['mbedtls_ssl_init', 'mbedtls_mpi_init']
        
        matches = matcher.match(tokens, signatures)
        assert len(matches) == 2
