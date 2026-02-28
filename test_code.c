
#include <stdio.h>

// Exact match
void mbedtls_ssl_async_cancel_t(void) {
    printf("cancel");
}

// Fuzzy match (prefix)
void mbedtls_mpi_read_string(void) {
    printf("mpi");
}

// Fuzzy match (substring)
void test_ssl_async_resume(void) {
    // Should match mbedtls_ssl_async_resume_t potentially
}

int main() {
    mbedtls_ssl_async_cancel_t();
    return 0;
}
