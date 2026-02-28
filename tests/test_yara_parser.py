"""
YARA解析器单元测试
"""
import pytest
from app.core.yara_parser import YaraParser


class TestYaraParser:
    """YARA解析器测试类"""
    
    @pytest.fixture
    def parser(self):
        return YaraParser()
    
    @pytest.fixture
    def sample_yara_content(self):
        return '''
rule mbedtls_ssl_init {
    meta:
        library = "mbedtls"
        version = "3.0.0"
        function = "mbedtls_ssl_init"
    strings:
        $func = "mbedtls_ssl_init"
    condition:
        $func
}

rule mbedtls_aes_encrypt {
    meta:
        library = "mbedtls"
        version = "3.0.0"
        function = "mbedtls_aes_crypt_ecb"
    strings:
        $func = "mbedtls_aes_crypt_ecb"
    condition:
        $func
}
'''
    
    def test_parse_single_rule(self, parser):
        """测试解析单个规则"""
        content = '''
rule test_rule {
    meta:
        library = "testlib"
        function = "test_func"
    strings:
        $func = "test_func"
    condition:
        $func
}
'''
        rules = parser.parse(content)
        assert len(rules) == 1
        assert rules[0]['name'] == 'test_rule'
        assert rules[0]['meta']['library'] == 'testlib'
        assert rules[0]['meta']['function'] == 'test_func'
    
    def test_parse_multiple_rules(self, parser, sample_yara_content):
        """测试解析多个规则"""
        rules = parser.parse(sample_yara_content)
        assert len(rules) == 2
        assert rules[0]['name'] == 'mbedtls_ssl_init'
        assert rules[1]['name'] == 'mbedtls_aes_encrypt'
    
    def test_parse_meta_fields(self, parser, sample_yara_content):
        """测试解析meta字段"""
        rules = parser.parse(sample_yara_content)
        meta = rules[0]['meta']
        assert meta['library'] == 'mbedtls'
        assert meta['version'] == '3.0.0'
        assert meta['function'] == 'mbedtls_ssl_init'
    
    def test_parse_strings_section(self, parser):
        """测试解析strings部分"""
        content = '''
rule test_strings {
    meta:
        library = "test"
    strings:
        $s1 = "string_one"
        $s2 = "string_two"
    condition:
        any of them
}
'''
        rules = parser.parse(content)
        assert len(rules) == 1
        assert 'strings' in rules[0]
    
    def test_parse_empty_content(self, parser):
        """测试解析空内容"""
        rules = parser.parse('')
        assert rules == []
    
    def test_parse_invalid_content(self, parser):
        """测试解析无效内容"""
        rules = parser.parse('this is not a valid yara file')
        assert rules == []
    
    def test_parse_rule_without_meta(self, parser):
        """测试解析没有meta的规则"""
        content = '''
rule no_meta_rule {
    strings:
        $s = "test"
    condition:
        $s
}
'''
        rules = parser.parse(content)
        assert len(rules) == 1
        assert rules[0]['name'] == 'no_meta_rule'
