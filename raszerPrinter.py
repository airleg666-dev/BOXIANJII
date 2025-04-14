import json
import socket

class RazerPrinter:

    def __init__(self, host, port):
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # self.client_socket.connect((host, port))

    def login(self, password='123456'):
        d = {'F': 'Login_C2S', 'password': password}
        cmd = json.dumps(d) + '#'
        print(cmd)

    def get_all_device(self):
        d = {'F': 'GetAllDevices_C2S'}
        cmd = json.dumps(d) + '#'
        print(cmd)

    def get_all_docs(self):
        d = {'F': 'GetAllDocs_C2S'}
        cmd = json.dumps(d) + '#'

    def open_doc(self, docPath):
        d = {'F': 'OpenDocPath_C2S', 'docPath': docPath}
        cmd = json.dumps(d) + '#'

    def start_curve(self, device='Device1'):
        d = {'F': 'DevsMark_C2S', 'devs': [device]}
        cmd = json.dumps(d) + '#'

        print(cmd)

    def get_curve_status(self):
        d = {'F': 'GetMarkStatus_C2S'}
        cmd = json.dumps(d) + '#'

        print(cmd)

    def stop_curve(self):
        d = {'F': 'NowStopMark_C2S'}
        cmd = json.dumps(d) + '#'

    def set_text_info(self, doc: str, index: int, text: str, x:int, y:int):
        d = {'F': 'SetTextInfo_C2S', 'Doc': doc, 'PosIndex': index, 'PosX': x, 'PosY': y}
        cmd = json.dumps(d) + '#'

        print(cmd)

    def execute_cmd(self, cmd: str) -> str:
        if self.client_socket.send(cmd.encode('utf-8')):
            recv = self.client_socket.recv(128)
            return recv.decode('utf-8')
        return ''


rp = RazerPrinter('127.0.0.1', 1111)
rp.login()
rp.start_curve()
rp.set_text_info('D://', 0, 'Test text', 0, 0)



