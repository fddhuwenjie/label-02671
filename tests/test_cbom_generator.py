"""
CBOM生成器单元测试
"""
import pytest
from app.core.cbom_generator import CBOMGenerator


class TestCBOMGenerator:
    """CBOM生成器测试类"""
    
    @pytest.fixture
    def generator(self):
        return CBOMGenerator()
    
    @pytest.fixture
    def sample_matches(self):
        return [
            {
                'file_path': '/app/test/crypto.c',
                'matched_token': 'mbedtls_ssl_init',
                'score': 1.0,
                'signature': {
                    'name': 'mbedtls_ssl_init',
                    'meta': {
                        'library': 'mbedtls',
                        'version': '3.0.0',
                        'function': 'mbedtls_ssl_init'
                    }
                }
            },
            {
                'file_path': '/app/test/crypto.c',
                'matched_token': 'mbedtls_aes_encrypt',
                'score': 0.95,
                'signature': {
                    'name': 'mbedtls_aes_encrypt',
                    'meta': {
                        'library': 'mbedtls',
                        'version': '3.0.0',
                        'function': 'mbedtls_aes_crypt_ecb'
                    }
                }
            },
            {
                'file_path': '/app/test/ssl.c',
                'matched_token': 'EVP_EncryptInit',
                'score': 1.0,
                'signature': {
                    'name': 'openssl_evp_init',
                    'meta': {
                        'library': 'openssl',
                        'version': '1.1.1',
                        'function': 'EVP_EncryptInit'
                    }
                }
            }
        ]
    
    def test_generate_report(self, generator, sample_matches):
        """测试生成CBOM报告"""
        report = generator.generate(
            matches=sample_matches,
            target_path='/app/test',
            language='c',
            signature_files=['mbedtls.yar', 'openssl.yar'],
            total_files_scanned=10,
            scan_duration=1.5
        )
        
        assert report is not None
        assert 'metadata' in report
        assert 'components' in report
    
    def test_report_metadata(self, generator, sample_matches):
        """测试报告元数据"""
        report = generator.generate(
            matches=sample_matches,
            target_path='/app/test',
            language='c',
            signature_files=['test.yar'],
            total_files_scanned=5,
            scan_duration=2.0
        )
        
        metadata = report['metadata']
        assert metadata['target_path'] == '/app/test'
        assert metadata['language'] == 'c'
        assert metadata['total_files_scanned'] == 5
        assert metadata['scan_duration'] == 2.0
    
    def test_components_grouping(self, generator, sample_matches):
        """测试组件按库分组"""
        report = generator.generate(
            matches=sample_matches,
            target_path='/app/test',
            language='c',
            signature_files=['test.yar'],
            total_files_scanned=10,
            scan_duration=1.0
        )
        
        components = report['components']
        library_names = [c['library'] for c in components]
        assert 'mbedtls' in library_names
        assert 'openssl' in library_names
    
    def test_empty_matches(self, generator):
        """测试空匹配结果"""
        report = generator.generate(
            matches=[],
            target_path='/app/test',
            language='c',
            signature_files=['test.yar'],
            total_files_scanned=10,
            scan_duration=0.5
        )
        
        assert report is not None
        assert report['components'] == []
        assert report['metadata']['total_matches'] == 0
    
    def test_report_format(self, generator, sample_matches):
        """测试报告格式符合CBOM规范"""
        report = generator.generate(
            matches=sample_matches,
            target_path='/app/test',
            language='c',
            signature_files=['test.yar'],
            total_files_scanned=10,
            scan_duration=1.0
        )
        
        # 检查必要字段
        assert 'bomFormat' in report or 'metadata' in report
        assert 'components' in report
        
        # 检查组件结构
        for component in report['components']:
            assert 'library' in component
            assert 'functions' in component or 'matches' in component
