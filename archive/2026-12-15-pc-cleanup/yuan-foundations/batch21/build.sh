set -eu
cd "$HOME/yuan-foundations/upstream/AlChemy/LambdaReactor"
cc -ansi -D_DEFAULT_SOURCE -O3 -I../IPC/Socket -I../IPC/Shmem -c main_turnover.c -o main_turnover.o
cc -o ALCHEMY_TURNOVER avl.o avlaccess.o getopt.o io.o lambda.o conversions.o options.o regex.o utilities.o randomexpr.o filter.o reactor_spatial.o interact.o ../IPC/Socket/socket.o ../IPC/Shmem/shmem.o peephole.o type_client.o main_turnover.o -lm
grep -n 'SWAP:\|YUAN_TURNOVER' main_turnover.c
