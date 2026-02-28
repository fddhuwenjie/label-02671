/**
 * 测试代码 - 包含密码学函数调用示例
 * 用于CBOM分析器测试
 */

#include <stdio.h>
#include <string.h>

// 模拟 mbedtls 函数调用
void test_mbedtls_functions() {
    // SSL 相关
    mbedtls_ssl_init(NULL);
    mbedtls_ssl_setup(NULL, NULL);
    mbedtls_ssl_handshake(NULL);
    mbedtls_ssl_read(NULL, NULL, 0);
    mbedtls_ssl_write(NULL, NULL, 0);
    mbedtls_ssl_close_notify(NULL);
    mbedtls_ssl_free(NULL);
    
    // MPI 相关 (同一库的不同模块)
    mbedtls_mpi_init(NULL);
    mbedtls_mpi_read_binary(NULL, NULL, 0);
    mbedtls_mpi_write_binary(NULL, NULL, 0);
    mbedtls_mpi_free(NULL);
    
    // AES 相关
    mbedtls_aes_init(NULL);
    mbedtls_aes_setkey_enc(NULL, NULL, 128);
    mbedtls_aes_crypt_ecb(NULL, 0, NULL, NULL);
    mbedtls_aes_free(NULL);
    
    // SHA 相关
    mbedtls_sha256_init(NULL);
    mbedtls_sha256_starts(NULL, 0);
    mbedtls_sha256_update(NULL, NULL, 0);
    mbedtls_sha256_finish(NULL, NULL);
    mbedtls_sha256_free(NULL);
}

// 模拟 OpenSSL 函数调用
void test_openssl_functions() {
    // EVP 加密
    EVP_CIPHER_CTX_new();
    EVP_EncryptInit_ex(NULL, NULL, NULL, NULL, NULL);
    EVP_EncryptUpdate(NULL, NULL, NULL, NULL, 0);
    EVP_EncryptFinal_ex(NULL, NULL, NULL);
    EVP_CIPHER_CTX_free(NULL);
    
    // RSA
    RSA_new();
    RSA_generate_key_ex(NULL, 2048, NULL, NULL);
    RSA_public_encrypt(0, NULL, NULL, NULL, 0);
    RSA_private_decrypt(0, NULL, NULL, NULL, 0);
    RSA_free(NULL);
    
    // SHA
    SHA256_Init(NULL);
    SHA256_Update(NULL, NULL, 0);
    SHA256_Final(NULL, NULL);
}

int main() {
    printf("Crypto function test\n");
    test_mbedtls_functions();
    test_openssl_functions();
    return 0;
}
