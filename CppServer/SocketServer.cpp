#include<cstdio>
#include<sys/socket.h>

int serverSocket = socket(AF_INET, SOCK_STREAM, 0);

int main()
{
    printf("Hello World!!\n");
    return 0;
}