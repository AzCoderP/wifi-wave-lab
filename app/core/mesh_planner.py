"""
Real Wi-Fi Mesh Planner Engine
Hesablama modeli: ITU-R P.1238 (Daxili məkanlar üçün) + Divar udulması
"""
import math
from typing import List, Dict, Tuple

# Fiziki Sabitlər (dB ilə təxmini itkilər)
WALL_LOSS = {
    "drywall": 3.0,      # Gipsokarton (yüngül)
    "brick": 6.0,        # Kərpic (orta)
    "concrete": 12.0,    # Beton (ağır)
    "glass": 2.0,        # Şüşə
    "wood": 4.0          # Ağac
}

FREQUENCY_LOSS_FACTOR = {
    "2.4": 20.0,         # 2.4 GHz üçün baza itki
    "5.0": 28.0,         # 5 GHz üçün baza itki (daha çox zəifləyir)
    "6.0": 32.0          # 6 GHz üçün baza itki
}

class MeshNode:
    def __init__(self, node_id: str, x: int, y: int, power: int = 20, freq: str = "2.4"):
        self.node_id = node_id
        self.x = x  # Grid koordinatı (0-100%)
        self.y = y
        self.power = power  # dBm (Tx Gücü)
        self.freq = freq    # "2.4", "5.0", "6.0"

class RoomWall:
    def __init__(self, x1: int, y1: int, x2: int, y2: int, material: str):
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2
        self.material = material
        self.loss = WALL_LOSS.get(material, 5.0)

class MeshPlanner:
    def __init__(self, width: int = 100, height: int = 100):
        self.width = width
        self.height = height
        self.nodes: List[MeshNode] = []
        self.walls: List[RoomWall] = []

    def add_node(self, node: MeshNode):
        self.nodes.append(node)

    def add_wall(self, wall: RoomWall):
        self.walls.append(wall)

    def _count_walls_intersect(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """
        İki nöqtə arasındakı xəttin kəsdiyi divarların ümumi itkisini hesablayır.
        Cohen-Sutherland xətt-kəsişmə alqoritmi ilə daha dəqiq hesablama.
        """
        total_loss = 0.0
        
        # Xətt tənliyi parametrik formada: P(t) = (x1 + t*(x2-x1), y1 + t*(y2-y1)), t∈[0,1]
        dx = x2 - x1
        dy = y2 - y1
        
        for wall in self.walls:
            # Divar xətti: Q(u) = (wx1 + u*(wx2-wx1), wy1 + u*(wy2-wy1)), u∈[0,1]
            wx1, wy1 = wall.x1, wall.y1
            wx2, wy2 = wall.x2, wall.y2
            dwx = wx2 - wx1
            dwy = wy2 - wy1
            
            # Paralellik testi (determinant)
            det = dx * dwy - dy * dwx
            if abs(det) < 0.0001:
                continue  # Xətlər paralel, kəsişmə yoxdur
            
            # Kəsişmə nöqtəsini tap
            det2 = (x1 - wx1) * dwy - (y1 - wy1) * dwx
            det3 = (x1 - wx1) * dy - (y1 - wy1) * dx
            
            t = det2 / det
            u = det3 / det
            
            # Kəsişmə hər iki xətt parçasının üzərindədirsə
            if 0 <= t <= 1 and 0 <= u <= 1:
                total_loss += wall.loss
        
        return total_loss

    def _point_line_distance(self, px, py, x1, y1, x2, y2):
        # Nöqtədən xətt parçasına qədər məsafə
        A = px - x1
        B = py - y1
        C = x2 - x1
        D = y2 - y1

        dot = A * C + B * D
        len_sq = C * C + D * D
        param = -1
        if len_sq != 0:
            param = dot / len_sq

        if param < 0:
            xx, yy = x1, y1
        elif param > 1:
            xx, yy = x2, y2
        else:
            xx = x1 + param * C
            yy = y1 + param * D

        dx = px - xx
        dy = py - yy
        return math.sqrt(dx * dx + dy * dy)

    def calculate_heatmap(self, resolution: int = 10) -> Dict[str, any]:
        """
        Otağı grid-ə bölür və hər nöqtədə signal gücünü (RSSI) hesablayır.
        Resolution: Hesablama dəqiqliyi (aşağı olsa tez, yüksək olsa dəqiq)
        """
        grid = []
        max_signal = -100
        min_signal = -30

        step = 100 // resolution

        for y in range(0, 101, step):
            row = []
            for x in range(0, 101, step):
                total_rssi = -100  # Başlanğıc siqnal (noise floor)
                
                for node in self.nodes:
                    # Məsafə (Evklid) - 100x100 grid, 10m otaq fərziyyəsi
                    dist = math.sqrt((x - node.x)**2 + (y - node.y)**2)
                    # Məsafəni metrlərə çevir (100px = 10m)
                    dist_meters = dist * 0.1
                    
                    if dist_meters < 0.5:
                        dist_meters = 0.5  # Minimum məsafə (routerin dərhal yanındakı nöqtə üçün)

                    # Free Space Path Loss (FSPL) təxmini
                    # FSPL(dB) ≈ 20log10(d) + 20log10(f) + C
                    # 2.4GHz üçün baza: ~40dB @ 1m, 5GHz üçün: ~48dB @ 1m
                    freq_factor = FREQUENCY_LOSS_FACTOR.get(node.freq, 20)
                    path_loss = freq_factor + (20 * math.log10(dist_meters))
                    
                    # Divar İtkisi
                    wall_loss = self._count_walls_intersect(node.x, node.y, x, y)
                    
                    # Son RSSI hesablama
                    rssi = node.power - path_loss - wall_loss
                    
                    # Ən güclü siqnalı seç (əgər birdən çox node varsa)
                    if rssi > total_rssi:
                        total_rssi = rssi
                
                # Clamp dəyərlər (realistik diapazon)
                if total_rssi > -30:
                    total_rssi = -30
                if total_rssi < -100:
                    total_rssi = -100

                row.append({"x": x, "y": y, "rssi": round(total_rssi, 1)})
                
                if total_rssi > max_signal:
                    max_signal = total_rssi
                if total_rssi < min_signal:
                    min_signal = total_rssi
            
            grid.append(row)

        return {
            "grid": grid,
            "max": max_signal,
            "min": min_signal,
            "nodes": [{"id": n.node_id, "x": n.x, "y": n.y} for n in self.nodes],
            "walls": [{"x1": w.x1, "y1": w.y1, "x2": w.x2, "y2": w.y2, "mat": w.material} for w in self.walls]
        }
