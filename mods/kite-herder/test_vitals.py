"""python3 test_vitals.py"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

import vitals

NETSTAT = """Name       Mtu   Network       Address            Ipkts Ierrs     Ibytes    Opkts Oerrs     Obytes  Coll
lo0        16384 <Link#1>                       900     0        900      900     0        900     0
lo0        16384 127           127.0.0.1        900     -        900      900     -        900     -
en0        1500  <Link#14>   aa:bb:cc:dd:ee:ff  100     0       5000       70     0       3000     0
en0        1500  192.168.1     192.168.1.7      100     -       5000       70     -       3000     -
en5*       1500  <Link#15>   aa:bb:cc:dd:ee:00    1     0         11        1     0         22     0
utun3      1380  <Link#20>                        5     0        777        5     0        888     0
"""
TUNNEL = "utun4      1500  10.8.0.4/32   10.8.0.4           5     -        777        5     -        888     -\n"


class Ports(unittest.TestCase):
    def test_only_real_ports_count_and_only_once(self):
        self.assertEqual(vitals.ports(NETSTAT), {"down": 5011, "up": 3022, "online": True, "vpn": False})

    def test_a_tunnel_with_an_address_is_a_vpn(self):
        self.assertTrue(vitals.ports(NETSTAT + TUNNEL)["vpn"])

    def test_a_made_up_address_is_not_online(self):
        self.assertFalse(vitals.ports(NETSTAT.replace("192.168.1.7", "169.254.9.9"))["online"])


class Top(unittest.TestCase):
    def test_a_program_is_all_its_processes(self):
        out = ("  10  80.5 /Applications/Google Chrome.app/Contents/Frameworks/X.framework/Helpers/Google Chrome Helper.app/Contents/MacOS/Google Chrome Helper\n"
               "  11  30.0 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome\n  12 150.0 /opt/homebrew/bin/node\n"
               "  13   9.0 /Users/me/.local/share/claude/versions/2.1.190\n  14   0.1 /usr/libexec/quiet\nbroken\n")
        got = vitals.top(out, {10: 2**30, 11: 3 * 2**30, 12: 2**28, 13: 2**30, 14: 0}.get)
        self.assertEqual(got["cpu"], [{"name": "node", "percent": 150.0}, {"name": "Google Chrome", "percent": 110.5}, {"name": "Claude Code", "percent": 9.0}])
        self.assertEqual(got["memory"], [{"name": "Google Chrome", "bytes": 4 * 2**30}, {"name": "Claude Code", "bytes": 2**30}])

    def test_reads_its_own_footprint(self):
        import os
        self.assertGreater(vitals.footprint(os.getpid()), 2**20)


class ThisMac(unittest.TestCase):
    def test_reads_everything_quietly(self):
        r = subprocess.run([sys.executable, "-I", "-S", str(Path(__file__).with_name("vitals.py"))], capture_output=True, text=True, timeout=10)
        self.assertEqual(r.stderr, "")
        got = json.loads(r.stdout)
        self.assertEqual(len(got["cpu"]), 4)
        self.assertTrue(0 < got["memory"]["used"] < got["memory"]["total"])
        self.assertIn(got["memory"]["pressure"], (1, 2, 4))
        self.assertTrue(0 < got["disk"]["free"] < got["disk"]["total"])
        self.assertGreater(got["network"]["down"], 0)


if __name__ == "__main__":
    unittest.main()
