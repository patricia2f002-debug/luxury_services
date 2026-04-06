from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from datetime import datetime

historique = []

class MonServeur(BaseHTTPRequestHandler):
    def do_GET(self):
        # Sert le fichier index.html
        try:
            with open("index.html", "rb") as f:
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(f.read())
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()
            self.wfile.write("Fichier index.html non trouvé".encode("utf-8"))

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        data = self.rfile.read(content_length).decode()
        parsed = parse_qs(data)

        nom = parsed.get("nom", [""])[0]
        prenom = parsed.get("prenom", [""])[0]
        service = parsed.get("service", [""])[0]
        date_service = parsed.get("date_service", [""])[0]

        now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        transaction = {
            "nom": nom,
            "prenom": prenom,
            "service": service,
            "date_service": date_service,
            "heure": now
        }

        historique.append(transaction)

        # Sauvegarde dans fichier
        with open("transactions.txt", "a", encoding="utf-8") as f:
            f.write(f"{now} | {prenom} {nom} | {service} | {date_service}\n")

        # Affichage terminal stylé
        print("\n" + "="*50)
        print("💼 NOUVELLE TRANSACTION")
        print("="*50)
        print(f"👤 {prenom} {nom}")
        print(f"🛎 {service}")
        print(f"📅 {date_service}")
        print(f"⏱ {now}")
        print("="*50)

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        # Générer historique HTML
        historique_html = ""
        for t in historique[::-1]:
            historique_html += f"""
            <tr>
                <td>{t['heure']}</td>
                <td>{t['prenom']} {t['nom']}</td>
                <td>{t['service']}</td>
                <td>{t['date_service']}</td>
            </tr>
            """

        response = f"""
        <html>
        <head>
        <style>
        body {{
            font-family: Arial;
            background: #111;
            color: white;
            text-align: center;
        }}
        .box {{
            background: white;
            color: black;
            padding: 20px;
            width: 500px;
            margin: 30px auto;
            border-radius: 10px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        td, th {{
            border: 1px solid #ccc;
            padding: 8px;
        }}
        th {{
            background: gold;
        }}
        button {{
            margin-top: 15px;
            padding: 10px;
            border-radius: 5px;
            border: none;
            background: gold;
            color: black;
            cursor: pointer;
        }}
        button:hover {{
            background: black;
            color: gold;
        }}
        </style>
        </head>
        <body>

        <div class="box">
        <h2>✅ Paiement confirmé</h2>
        <p>Merci {prenom} {nom}</p>
        <p>Service : {service}</p>
        <p>Date : {date_service}</p>
        </div>

        <div class="box">
        <h3>📊 Historique des réservations</h3>
        <table>
        <tr>
            <th>Date</th>
            <th>Client</th>
            <th>Service</th>
            <th>Réservation</th>
        </tr>
        {historique_html}
        </table>
        <button onclick="window.location.href='index.html'">Nouvelle réservation</button>
        </div>

        </body>
        </html>
        """

        self.wfile.write(response.encode("utf-8"))

serveur = HTTPServer(('0.0.0.0', 8080), MonServeur)
print("🚀 Serveur PRO lancé sur http://localhost:8080")
serveur.serve_forever()
