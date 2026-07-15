from fastapi import FastAPI, HTTPException
import time

app = FastAPI()


class Server:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.healthy = True
        self.active_connections = 0
        self.total_requests = 0


class LoadBalancer:
    def __init__(self, algorithm: str = "round_robin"):
        self.servers = []
        self.algorithm = algorithm
        self.current_index = 0

    def add_server(self, host: str, port: int):
        server = Server(host=host, port=port)
        self.servers.append(server)
        return server

    def remove_server(self, host: str, port: int):
        self.servers = [
            s for s in self.servers if not (s.host == host and s.port == port)
        ]

    def get_healthy_servers(self):
        return [s for s in self.servers if s.healthy]

    def get_next_server(self):
        healthy = self.get_healthy_servers()
        if not healthy:
            raise Exception("No healthy servers available")

        if self.algorithm == "round_robin":
            return self._round_robin(healthy)
        elif self.algorithm == "least_connections":
            return self._least_connections(healthy)
        else:
            return self._round_robin(healthy)

    def _round_robin(self, servers):
        server = servers[self.current_index % len(servers)]
        self.current_index += 1
        server.active_connections += 1
        server.total_requests += 1
        return server

    def _least_connections(self, servers):
        server = min(servers, key=lambda s: s.active_connections)
        server.active_connections += 1
        server.total_requests += 1
        return server

    def release_connection(self, server):
        if server.active_connections > 0:
            server.active_connections -= 1

    def mark_unhealthy(self, host: str, port: int):
        for s in self.servers:
            if s.host == host and s.port == port:
                s.healthy = False
                return

    def mark_healthy(self, host: str, port: int):
        for s in self.servers:
            if s.host == host and s.port == port:
                s.healthy = True
                return

    def get_stats(self):
        return [
            {
                "host": s.host,
                "port": s.port,
                "healthy": s.healthy,
                "active_connections": s.active_connections,
                "total_requests": s.total_requests,
            }
            for s in self.servers
        ]


lb = LoadBalancer(algorithm="round_robin")
lb.add_server("192.168.1.1", 8080)
lb.add_server("192.168.1.2", 8080)
lb.add_server("192.168.1.3", 8080)


@app.get("/route")
def route_request():
    try:
        server = lb.get_next_server()
        response = {
            "routed_to": f"{server.host}:{server.port}",
            "active_connections": server.active_connections,
        }
        lb.release_connection(server)
        return response
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/servers/add")
def add_server(host: str, port: int):
    lb.add_server(host, port)
    return {"message": f"Added {host}:{port}"}


@app.post("/servers/health")
def set_health(host: str, port: int, healthy: bool):
    if healthy:
        lb.mark_healthy(host, port)
    else:
        lb.mark_unhealthy(host, port)
    return {"message": f"{host}:{port} marked {'healthy' if healthy else 'unhealthy'}"}


@app.get("/servers/stats")
def stats():
    return lb.get_stats()


@app.post("/algorithm")
def change_algorithm(algo: str):
    lb.algorithm = algo
    return {"message": f"Switched to {algo}"}