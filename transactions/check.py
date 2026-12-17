"""Run only against a scratch database. No driver dependency."""
import os
import subprocess as sp
import time
import uuid

name = 'restore_' + uuid.uuid4().hex
cmd = ['psql', '-XqAt', '-v', 'ON_ERROR_STOP=1']
os.environ['PGOPTIONS'] = '-c statement_timeout=10000 -c idle_in_transaction_session_timeout=15000'


def sql(query):
    return sp.check_output(cmd + ['-c', query], text=True, timeout=15).strip()


def expect(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def race(commit):
    sql(f"UPDATE {name} SET rev=1, payload='original'")
    tag = name + '_second'
    with sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, text=True) as first:
        first.stdin.write(f"BEGIN; UPDATE {name} SET rev=2,payload='first' WHERE rev=1; SELECT pg_backend_pid();\n")
        first.stdin.flush()
        pid = int(first.stdout.readline())
        query = f"UPDATE {name} SET rev=rev+1,payload='second' WHERE rev=1 RETURNING rev"
        with sp.Popen(cmd + ['-c', query], env=dict(os.environ, PGAPPNAME=tag),
                      stdout=sp.PIPE, text=True) as second:
            try:
                deadline = time.monotonic() + 5
                while sql(f"""SELECT count(*) FROM pg_stat_activity
                    WHERE application_name='{tag}' AND {pid}=ANY(pg_blocking_pids(pid))""") != '1':
                    if time.monotonic() > deadline:
                        raise TimeoutError('No lock wait observed')
                    time.sleep(.05)
                first.communicate('COMMIT;\n' if commit else 'ROLLBACK;\n', timeout=5)
                expect(first.returncode, 0)
                result = second.communicate(timeout=10)[0].strip()
                expect(second.returncode, 0)
                expect(result, '' if commit else '2')
                expect(sql(f'SELECT rev,payload FROM {name}'), '2|first' if commit else '2|second')
                print('Observed lock wait and verified', 'commit conflict' if commit else 'rollback recovery')
            finally:
                if first.poll() is None:
                    first.kill()


if __name__ == '__main__':
    sql(f"CREATE TABLE {name}(id int PRIMARY KEY, rev int NOT NULL, payload text NOT NULL)")
    try:
        sql(f"INSERT INTO {name} VALUES (1,1,'original')")
        race(True)
        race(False)
        expect(sql(f"UPDATE {name} SET rev=3 WHERE rev=1 RETURNING rev"), '')
        expect(sql(f'SELECT rev,payload FROM {name}'), '2|second')
        print('Rejected stale replay')
    finally:
        sql(f'DROP TABLE {name}')
