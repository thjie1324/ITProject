# cpu_stress.py
import multiprocessing
import time

def burn_cpu():
    """하나의 CPU 코어에 무한 루프로 부하를 주는 함수"""
    while True:
        pass

if __name__ == "__main__":
    # 내 컴퓨터의 CPU 코어 개수를 알아냄
    num_cores = multiprocessing.cpu_count()
    print(f"총 {num_cores}개의 CPU 코어에 부하를 주기 시작합니다.")
    print("테스트를 중지하려면 이 터미널에서 Ctrl+C 를 누르세요.")

    processes = []
    # 각 코어에 대해 부하를 주는 프로세스를 생성하고 시작
    for _ in range(num_cores):
        p = multiprocessing.Process(target=burn_cpu)
        p.daemon = True
        p.start()
        processes.append(p)

    # 메인 프로세스는 Ctrl+C 입력을 기다리기 위해 대기
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n부하 테스트를 중지합니다...")
        # 모든 자식 프로세스 종료
        for p in processes:
            p.terminate()
        print("모든 부하 프로세스가 종료되었습니다.")
