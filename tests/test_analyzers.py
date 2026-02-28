"""
语言分析器单元测试
"""
import pytest
import tempfile
import os
from app.analyzers import get_analyzer
from app.analyzers.c_analyzer import CAnalyzer
from app.analyzers.python_analyzer import PythonAnalyzer
from app.analyzers.java_analyzer import JavaAnalyzer


class TestCAnalyzer:
    """C语言分析器测试类"""
    
    @pytest.fixture
    def analyzer(self):
        return CAnalyzer()
    
    @pytest.fixture
    def sample_c_code(self):
        return '''
#include <stdio.h>
#include <string.h>

void test_function() {
    mbedtls_ssl_init(NULL);
    mbedtls_aes_encrypt(data, key, output);
    printf("Hello World");
}

int main() {
    test_function();
    EVP_CIPHER_CTX_new();
    return 0;
}
'''
    
    def test_extract_tokens(self, analyzer, sample_c_code):
        """测试提取C代码中的函数调用"""
        tokens = analyzer.extract_tokens(sample_c_code)
        assert 'mbedtls_ssl_init' in tokens
        assert 'mbedtls_aes_encrypt' in tokens
        assert 'printf' in tokens
        assert 'EVP_CIPHER_CTX_new' in tokens
    
    def test_scan_file(self, analyzer, sample_c_code):
        """测试扫描单个文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.c', delete=False) as f:
            f.write(sample_c_code)
            f.flush()
            
            try:
                result = analyzer.scan_file(f.name)
                assert len(result) > 0
            finally:
                os.unlink(f.name)
    
    def test_scan_directory(self, analyzer, sample_c_code):
        """测试扫描目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # 创建测试文件
            test_file = os.path.join(tmpdir, 'test.c')
            with open(test_file, 'w') as f:
                f.write(sample_c_code)
            
            results = analyzer.scan_directory(tmpdir)
            assert len(results) > 0
    
    def test_file_extensions(self, analyzer):
        """测试支持的文件扩展名"""
        extensions = analyzer.get_extensions()
        assert '.c' in extensions
        assert '.h' in extensions


class TestPythonAnalyzer:
    """Python分析器测试类"""
    
    @pytest.fixture
    def analyzer(self):
        return PythonAnalyzer()
    
    @pytest.fixture
    def sample_python_code(self):
        return '''
import hashlib
from cryptography.fernet import Fernet

def encrypt_data():
    key = Fernet.generate_key()
    cipher = Fernet(key)
    hashlib.sha256(b"data")
    return cipher.encrypt(b"secret")

class CryptoHelper:
    def __init__(self):
        self.hasher = hashlib.md5()
    
    def hash_data(self, data):
        return hashlib.sha512(data).hexdigest()
'''
    
    def test_extract_tokens(self, analyzer, sample_python_code):
        """测试提取Python代码中的函数调用"""
        tokens = analyzer.extract_tokens(sample_python_code)
        # 应该包含函数调用
        assert any('sha256' in t or 'Fernet' in t for t in tokens)
    
    def test_scan_file(self, analyzer, sample_python_code):
        """测试扫描单个Python文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(sample_python_code)
            f.flush()
            
            try:
                result = analyzer.scan_file(f.name)
                assert len(result) > 0
            finally:
                os.unlink(f.name)
    
    def test_file_extensions(self, analyzer):
        """测试支持的文件扩展名"""
        extensions = analyzer.get_extensions()
        assert '.py' in extensions


class TestJavaAnalyzer:
    """Java分析器测试类"""
    
    @pytest.fixture
    def analyzer(self):
        return JavaAnalyzer()
    
    @pytest.fixture
    def sample_java_code(self):
        return '''
import javax.crypto.Cipher;
import java.security.MessageDigest;

public class CryptoExample {
    public void encrypt() {
        Cipher cipher = Cipher.getInstance("AES");
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        cipher.init(Cipher.ENCRYPT_MODE, key);
        md.update(data);
    }
}
'''
    
    def test_extract_tokens(self, analyzer, sample_java_code):
        """测试提取Java代码中的函数调用"""
        tokens = analyzer.extract_tokens(sample_java_code)
        assert any('getInstance' in t or 'Cipher' in t for t in tokens)
    
    def test_file_extensions(self, analyzer):
        """测试支持的文件扩展名"""
        extensions = analyzer.get_extensions()
        assert '.java' in extensions


class TestGetAnalyzer:
    """测试分析器工厂函数"""
    
    def test_get_c_analyzer(self):
        """测试获取C分析器"""
        analyzer = get_analyzer('c')
        assert isinstance(analyzer, CAnalyzer)
    
    def test_get_cpp_analyzer(self):
        """测试获取C++分析器"""
        analyzer = get_analyzer('cpp')
        assert analyzer is not None
    
    def test_get_python_analyzer(self):
        """测试获取Python分析器"""
        analyzer = get_analyzer('python')
        assert isinstance(analyzer, PythonAnalyzer)
    
    def test_get_java_analyzer(self):
        """测试获取Java分析器"""
        analyzer = get_analyzer('java')
        assert isinstance(analyzer, JavaAnalyzer)
    
    def test_invalid_language(self):
        """测试无效语言"""
        with pytest.raises(ValueError):
            get_analyzer('invalid_language')
