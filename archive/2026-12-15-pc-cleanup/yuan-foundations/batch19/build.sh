set -eu
root=$HOME/yuan-foundations
mkdir -p "$root/batch19"
cd "$root/batch19"
tar -xzf /mnt/c/Users/rino/yuan-foundations/b19-derived.tar.gz
gzip -dc /mnt/c/Users/rino/yuan-foundations/b19-world8.gz > world8
sha256sum world8
cp upstream/AlChemy-core/LambdaReactor/main_physics.c upstream/AlChemy-core/LambdaReactor/reactor_spatial.c "$root/upstream/AlChemy/LambdaReactor/"
cd "$root/upstream/AlChemy/LambdaReactor"
cc -ansi -D_DEFAULT_SOURCE -O3 -I../IPC/Socket -I../IPC/Shmem -c main_physics.c -o main_physics.o
cc -ansi -D_DEFAULT_SOURCE -O3 -I../IPC/Socket -I../IPC/Shmem -c reactor_spatial.c -o reactor_spatial.o
cc -o ALCHEMY_PHYSICS avl.o avlaccess.o getopt.o io.o lambda.o conversions.o options.o regex.o utilities.o randomexpr.o filter.o reactor_spatial.o interact.o ../IPC/Socket/socket.o ../IPC/Shmem/shmem.o peephole.o type_client.o main_physics.o -lm
ls -l ALCHEMY_PHYSICS
