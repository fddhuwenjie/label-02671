
#include <stdio.h>

void main() {
    mbedtls_ssl_init();
    mbedtls_mpi_init(); // Should be fuzzy matched if rule allows or library prefix matches
}
