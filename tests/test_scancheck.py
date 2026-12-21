"""Unit tests for scripts/scancheck.py: the scan answers it builds and the combinations it runs.
ebusd itself is not started here (scripts/check.sh runs the check on the compiled tree).

Run with:
  python3 -m unittest discover -s tests -v
"""
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("scancheck", os.path.join(HERE, "..", "scripts", "scancheck.py"))
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


class ScanCheck(unittest.TestCase):
    def test_answer_carries_software_and_hardware(self):
        self.assertEqual(sc.answer("0315", "0301"), "0a50572020202003150301")
        self.assertEqual(sc.answer(None, "5103"), "0a50572020202000005103")
        self.assertEqual(sc.answer(None, None), "0a5057202020200000ffff")

    def test_combinations_cover_every_file_of_a_shared_address(self):
        with tempfile.TemporaryDirectory() as lot:
            for name in ("08.w.bc1.SW1104.csv", "08.w.ob.HW5103.csv", "08..hc.csv", "15.w.ka.csv",
                         "18.w.bc2.SW1104.csv"):
                open(os.path.join(lot, name), "w").close()
            files = sc.lot_files(lot)
            self.assertEqual(sorted(files), ["08", "15", "18"])  # 08..hc is upstream's, not a lot file
            combos = list(sc.combinations(files))
            self.assertEqual(len(combos), 2)
            self.assertEqual({c["08"][0] for c in combos}, {"08.w.bc1.SW1104.csv", "08.w.ob.HW5103.csv"})
            self.assertTrue(all(c["15"] == ("15.w.ka.csv", None, None, "") for c in combos))

    def test_answer_variants_of_a_hardware_condition(self):
        hdr = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type\n"
        with tempfile.TemporaryDirectory() as lot:
            with open(os.path.join(lot, "35.w.fs1.csv"), "w") as f:
                f.write(hdr + "*[id_hw],scan,,,,HW\nr,,,Public,x,,,5022,,s,,UCH\n"
                        "[id_hw=0]r,,NOT_YET_CONFIRMED,FbA,x,,,0902,,s,,UCH\n"
                        "[id_hw=0]r,,NOT_YET_CONFIRMED,FbB,x,,,0902,,s,,UCH\n")
            open(os.path.join(lot, "15.w.ka.csv"), "w").close()
            self.assertEqual(sc.own_conditions(os.path.join(lot, "35.w.fs1.csv")), {("HW", "0000"): {"FbA", "FbB"}})
            files = sc.lot_files(lot)
            self.assertEqual(files["35"], [("35.w.fs1.csv", None, None, ""), ("35.w.fs1.csv", None, "0000", "HW0000")])
            self.assertEqual(len(list(sc.combinations(files))), 2)
            self.assertEqual(sc.entry_label(files["35"][1]), "35.w.fs1.csv at HW0000")
            listed = "r,fs1,Public,x,,35,5022,,s,,UCH\nr,fs1,FbA,x,,35,0902,,s,,UCH\n"
            # the remote control (hardware 0000): FbB missing; an FS 2.0 (ff ff): FbA available
            got = sc.condition_problems({"35": listed}, lot, {"35": files["35"][1]}, "run")
            self.assertEqual(len(got), 1)
            self.assertIn("1 messages of [HW=0000] in 35.w.fs1.csv missing at 35 (FbB)", got[0])
            got = sc.condition_problems({"35": listed}, lot, {"35": files["35"][0]}, "run")
            self.assertIn("available at 35 (FbA)", got[0])
            self.assertEqual(sc.condition_problems({"35": "r,fs1,Public,x,,35,5022,,s,,UCH\n"}, lot,
                                                   {"35": files["35"][0]}, "run"), [])

    def test_a_condition_value_other_than_a_number_is_refused(self):
        hdr = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type\n"
        with tempfile.TemporaryDirectory() as lot:
            with open(os.path.join(lot, "35.w.fs1.csv"), "w") as f:
                f.write(hdr + "*[id_hw],scan,,,,HW\n[id_hw=0;1]r,,,FbA,x,,,0902,,s,,UCH\n")
            with self.assertRaises(ValueError):
                sc.lot_files(lot)

    def lot(self, d):
        hdr = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type\n"
        files = {
            "broadcast.csv": hdr + "*[id_15_mf],scan,,,,MF,15\n"
                               "[id_15_mf=80]u,Ka,,Status,manager,f1,fe,500a,,s,,UCH\n"
                               "u,Broadcast,,KaStatus,any,,fe,500a,,s,,UCH\n",
            "08.w.ob.HW5103.csv": hdr + "*[id_08_mf],scan,,,,MF,08\n[id_08_mf=80]u,,,Status,oil,f1,fe,500a,,s,,UCH\n",
            "08.w.bc1.SW1104.csv": hdr + "r,,,Other,x,,,5022,,s,,UCH\n",
            "15.w.ka.csv": hdr + "r,,,Other,x,,,5022,,s,,UCH\n",
        }
        for name, text in files.items():
            with open(os.path.join(d, name), "w") as f:
                f.write(text)

    def test_status_messages_read_conditions_and_circuits(self):
        with tempfile.TemporaryDirectory() as d:
            self.lot(d)
            got = {(s[1], s[2], s[3], frozenset(s[4])) for s in sc.status_messages(d)}
            self.assertEqual(got, {("ka", "Status", "f1", frozenset({"15"})),
                                   ("broadcast", "KaStatus", "", frozenset()),
                                   ("ob", "Status", "f1", frozenset({"08"}))})

    def test_expected_status_follows_the_sender(self):
        with tempfile.TemporaryDirectory() as d:
            self.lot(d)
            st = sc.status_messages(d)
        self.assertEqual(sc.expected_status(st, {"08.w.ob.HW5103.csv", "15.w.ka.csv"}), "ka/Status")
        self.assertEqual(sc.expected_status(st, {"08.w.bc1.SW1104.csv", "15.w.ka.csv"}), "ka/Status")
        self.assertEqual(sc.expected_status(st, {"08.w.ob.HW5103.csv"}), "ob/Status")
        self.assertEqual(sc.expected_status(st, {"08.w.bc1.SW1104.csv"}), "broadcast/KaStatus")
        self.assertIn("ka", sc.MANAGERS)

    def test_answer_of_another_manufacturer(self):
        self.assertEqual(sc.answer("2522", "1112", "10", "19146"), "0a10313931343625221112")
        self.assertEqual(sc.answer("2522", None, "10", "00000"), "0a1030303030302522ffff")

    def test_own_files_and_their_manufacturer(self):
        hdr = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type,divisor/values\n"
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "wolf"))
            os.makedirs(os.path.join(d, "tem"))
            with open(os.path.join(d, "broadcast.csv"), "w") as f:
                f.write(hdr + "r,Broadcast,,Id,identification,,,0704,,mf,,UCH,16=TEM;80=Kromschröder\n")
            for name in ("15..sol.SW2522.csv", "broadcast.csv", "notes.txt"):
                open(os.path.join(d, "tem", name), "w").close()
            self.assertEqual(sc.own_files(d, "wolf"), [("tem", "15..sol.SW2522.csv", "15", "", "2522", None)])
            self.assertEqual(sc.manufacturers(d), {"tem": "10", "kromschröder": "50"})

    def test_identification_read_in_a_device_file_is_refused(self):
        hdr = "type,circuit,level,name,comment,qq,zz,pbsb,id,*name,part,type\n"
        with tempfile.TemporaryDirectory() as d:
            for folder in ("wolf", "tem"):
                os.makedirs(os.path.join(d, folder))
            files = {
                # ebusd 26.1 after a scan of 15: "tem/15..sol.SW2522.csv:3: ERR: duplicate entry, duplicate ID"
                "tem/15..x.SW0000.csv": hdr + "*r,\nr,,,Id,ident,,,0704,,mf,,UCH\n",
                "tem/15..y.csv": hdr + "r,,,Id,ident,,15,0704,,mf,,UCH\n",
                # other address, longer ID, passive, root broadcast file: allowed
                "tem/16..z.csv": hdr + "r,,,Id,ident,,08,0704,,mf,,UCH\nr,,,More,x,,,0704,01,mf,,UCH\n"
                                       "u,,,IdAnswer,x,,fe,0704,,mf,,UCH\n",
                "broadcast.csv": hdr + "r,Broadcast,,Id,ident,,,0704,,mf,,UCH\n",
                "wolf/08.w.ob.csv": hdr + "[c=1]r,,,Id,ident,,,0704,,mf,,UCH\n",
            }
            for name, text in files.items():
                with open(os.path.join(d, name), "w") as f:
                    f.write(text)
            self.assertEqual(sc.identification_clashes(os.path.join(d, "tem/15..x.SW0000.csv")), [(3, "Id")])
            self.assertEqual(sc.identification_clashes(os.path.join(d, "tem/16..z.csv")), [])
            self.assertEqual(sc.identification_clashes(os.path.join(d, "broadcast.csv")), [])
            got = sc.static_problems(d, "wolf")
            self.assertEqual(len(got), 3)
            self.assertTrue(got[0].startswith("kromschroeder/08.w.ob.csv:2: Id"))
            self.assertTrue(any(g.startswith("tem/15..x.SW0000.csv:3: Id") for g in got))
            self.assertTrue(any(g.startswith("tem/15..y.csv:2: Id") for g in got))

    def test_problems_read_paths_with_their_folder(self):
        log = ("[main notice] read scan config file kromschroeder/08.w.ob.HW5103.csv for ID \"W\", SW0000, HW5103\n"
               "[main error] error reading scan config file tem/15..sol.SW2522.csv for ID \"19146\", SW2522, HW1112: "
               "ERR: duplicate entry, tem/15..sol.SW2522.csv:3: ERR: duplicate entry, duplicate ID\n")
        with tempfile.TemporaryDirectory() as cfg:
            os.makedirs(os.path.join(cfg, "tem"))
            with open(os.path.join(cfg, "tem", "15..sol.SW2522.csv"), "w") as f:
                f.write("type\n*r,\nr,,,Id\n")
            got = sc.problems(log, cfg, ["kromschroeder/08.w.ob.HW5103.csv", "tem/15..sol.SW2522.csv",
                                         "kromschroeder/15.w.ka.csv"], "run")
        self.assertEqual(got, ["run: kromschroeder/15.w.ka.csv not loaded for its own scan answer",
                               "run: tem/15..sol.SW2522.csv cut at line 3 of 3: duplicate entry, duplicate ID"])

if __name__ == "__main__":
    unittest.main()
