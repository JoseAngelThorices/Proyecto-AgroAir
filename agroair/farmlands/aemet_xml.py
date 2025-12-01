from datetime import datetime
from xml.etree import ElementTree
import requests
from aemet.models import Prediccion, PrediccionDia, PrediccionPorHoras
from typing import List

class XMLAemet:
    def __init__(self):
        self.base_url = "https://www.aemet.es/xml/municipios/localidad_{}.xml"

    def get_prediccion(self, municipio_code, periodo="dia"):
        """
        Devuelve un objeto Prediccion para el municipio especificado.
        """
        try:
            xml_data = self._fetch_xml(municipio_code)
            if periodo == "dia":
                return self._parse_prediccion(xml_data, municipio_code, periodo="dia")
            elif periodo == "horas":
                return self._parse_prediccion(xml_data, municipio_code, periodo="horas")
            else:
                raise ValueError("Periodo no soportado: 'dia' o 'horas'.")
        except Exception as e:
            print(f"Error al obtener la predicción: {e}")
            return None

    def _fetch_xml(self, municipio_code):
        """
        Descarga el XML de predicción para el municipio.
        """
        url = self.base_url.format(municipio_code)
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text

    def _parse_prediccion(self, xml_data, municipio_code, periodo="dia"):
        """
        Convierte el XML en un objeto Prediccion con PrediccionDia o PrediccionPorHoras.
        """
        root = ElementTree.fromstring(xml_data)

        provincia = root.findtext(".//provincia", None)
        nombre = root.findtext(".//nombre", None)
        elaborado = root.findtext(".//elaborado", None)

        # Convertir al formato '%Y-%m-%dT%H:%M:%S'
        elaborado = self._format_fecha(elaborado)

        if periodo == "dia":
            predicciones = [
                self._parse_dia(dia)
                for dia in root.findall(".//prediccion/dia")
            ]
        else:  # periodo == "horas"
            predicciones = [
                self._parse_horas(dia)
                for dia in root.findall(".//prediccion/dia")
            ]

        return Prediccion(
            provincia=provincia,
            version="1.0",
            id=municipio_code,
            origen="AEMET XML",
            elaborado=elaborado,
            prediccion=predicciones,
            nombre=nombre,
        )

    def _parse_dia(self, dia):
        """
        Convierte un día completo en un objeto PrediccionDia.
        """
        fecha = dia.attrib.get("fecha", None)
        fecha = self._format_fecha(fecha)

        def safe_int(value):
            return int(value) if value and value.isdigit() else None

        def safe_float(value):
            try:
                return float(value)
            except (ValueError, TypeError):
                return None

        def safe_text(value):
            return value if value else None

        return PrediccionDia(
            fecha=fecha,
            uv_max=safe_text(dia.findtext("uv_max", None)),
            racha_max={
                "value": safe_float(dia.findtext("racha_max", None)),
                "direccion": safe_text(""),
            },
            temperatura={
                "maxima": safe_int(dia.findtext("temperatura/maxima", None)),
                "minima": safe_int(dia.findtext("temperatura/minima", None)),
            },
            humedad_relativa={
                "maxima": safe_int(dia.findtext("humedad_relativa/maxima", None)),
                "minima": safe_int(dia.findtext("humedad_relativa/minima", None)),
            },
            estado_cielo=[
                {
                    "periodo": safe_text(e.attrib.get("periodo", None)),
                    "descripcion": safe_text(e.attrib.get("descripcion", None)),
                    "value": safe_text(e.text),
                }
                for e in dia.findall("estado_cielo")
            ],
            prob_precipitacion=[
                {
                    "periodo": safe_text(p.attrib.get("periodo", None)),
                    "value": safe_int(p.text),
                }
                for p in dia.findall("prob_precipitacion")
            ],
            viento=[
                {
                    "direccion": safe_text(v.findtext("direccion", None)),
                    "velocidad": safe_int(v.findtext("velocidad", None)),
                }
                for v in dia.findall("viento")
            ],
            cota_nieve_prov=[
                {
                    "periodo": safe_text(c.attrib.get("periodo", None)),
                    "value": safe_text(c.text),
                }
                for c in dia.findall("cota_nieve_prov")
            ],
        )

    def _parse_horas(self, dia):
        """
        Convierte cada dato por horas en un objeto PrediccionPorHoras.
        """
        fecha = dia.attrib.get("fecha", None)
        fecha = self._format_fecha(fecha)

        periodos = []

        def safe_int(value):
            return int(value) if value and value.isdigit() else None

        def safe_float(value):
            try:
                return float(value)
            except (ValueError, TypeError):
                return None

        def safe_text(value):
            return value if value else None

        for hora in dia.findall("hora"):
            periodos.append(
                PrediccionPorHoras(
                    fecha=fecha,
                    estadoCielo=[
                        {
                            "periodo": safe_text(e.attrib.get("periodo", None)),
                            "descripcion": safe_text(e.attrib.get("descripcion", None)),
                            "value": safe_text(e.text),
                        }
                        for e in hora.findall("estado_cielo")
                    ],
                    precipitacion=[
                        {
                            "periodo": safe_text(p.attrib.get("periodo", None)),
                            "value": safe_int(p.text),
                        }
                        for p in hora.findall("precipitacion")
                    ],
                    vientoAndRachaMax=[
                        {
                            "direccion": safe_text(v.findtext("direccion", None)),
                            "velocidad": safe_int(v.findtext("velocidad", None)),
                        }
                        for v in hora.findall("viento")
                    ],
                    humedadRelativa=[
                        {
                            "hora": safe_text(dato.attrib.get("hora", None)),
                            "value": safe_int(dato.text),
                        }
                        for dato in hora.findall("humedad_relativa/dato")
                    ],
                    temperatura={
                        "hora": safe_text(hora.attrib.get("hora", None)),
                        "value": safe_int(hora.findtext("temperatura/dato", None)),
                    },
                    sensTermica={
                        "hora": safe_text(hora.attrib.get("hora", None)),
                        "value": safe_int(hora.findtext("sens_termica/dato", None)),
                    },
                )
            )
        return periodos

    def _format_fecha(self, fecha):
        """
        Formatea una fecha al formato '%Y-%m-%dT%H:%M:%S'.
        """
        if not fecha:
            return None
        try:
            # Detectar y convertir diferentes formatos
            if "T" in fecha:
                return datetime.strptime(fecha, '%Y-%m-%dT%H:%M:%S').strftime('%Y-%m-%dT%H:%M:%S')
            else:
                return datetime.strptime(fecha, '%Y-%m-%d').strftime('%Y-%m-%dT%H:%M:%S')
        except ValueError:
            return None



def print_prediccion(prediccion: Prediccion):
    """
    Imprime los detalles de un objeto Prediccion.
    """
    if not prediccion:
        print("Predicción vacía o None.")
        return

    print(f"Provincia: {prediccion.provincia}")
    print(f"Nombre: {prediccion.nombre}")
    print(f"Elaborado: {prediccion.elaborado}")
    print(f"Versión: {prediccion.version}")
    print(f"Origen: {prediccion.origen}")
    print("Predicciones:")
    for dia in prediccion.prediccion:
        print_prediccion_dia(dia)
    print("\n")


def print_prediccion_dia(dia: PrediccionDia):
    """
    Imprime los detalles de un objeto PrediccionDia.
    """
    print(f"  Fecha: {dia.fecha}")
    print(f"  UV Máx: {dia.uvMax}")
    print("  Racha Máx:")
    print(f"    Valor: {dia.rachaMax.get('value')}, Dirección: {dia.rachaMax.get('direccion')}")
    print("  Temperatura:")
    print(f"    Máxima: {dia.temperatura.get('maxima')}, Mínima: {dia.temperatura.get('minima')}")
    print("  Humedad Relativa:")
    print(f"    Máxima: {dia.humedadRelativa.get('maxima')}, Mínima: {dia.humedadRelativa.get('minima')}")
    print("  Estado del Cielo:")
    for cielo in dia.estadoCielo:
        print(f"    Periodo: {cielo['periodo']}, Descripción: {cielo['descripcion']}, Valor: {cielo['value']}")
    print("  Probabilidad de Precipitación:")
    for pp in dia.probPrecipitacion:
        print(f"    Periodo: {pp['periodo']}, Valor: {pp['value']}")
    print("  Viento:")
    for viento in dia.viento:
        print(f"    Dirección: {viento['direccion']}, Velocidad: {viento['velocidad']}")
    print("  Cota de Nieve:")
    for cota in dia.cotaNieveProv:
        print(f"    Periodo: {cota['periodo']}, Valor: {cota['value']}")
    print("\n")


def print_prediccion_horas(horas: List[PrediccionPorHoras]):
    """
    Imprime los detalles de un objeto PrediccionPorHoras.
    """
    for hora in horas:
        print(f"  Fecha: {hora.fecha}")
        print("  Estado del Cielo:")
        for cielo in hora.estadoCielo:
            print(f"    Periodo: {cielo['periodo']}, Descripción: {cielo['descripcion']}, Valor: {cielo['value']}")
        print("  Precipitación:")
        for pp in hora.precipitacion:
            print(f"    Periodo: {pp['periodo']}, Valor: {pp['value']}")
        print("  Viento y Racha Máx:")
        for viento in hora.vientoAndRachaMax:
            print(f"    Dirección: {viento['direccion']}, Velocidad: {viento['velocidad']}")
        print("  Humedad Relativa:")
        for humedad in hora.humedadRelativa:
            print(f"    Hora: {humedad['hora']}, Valor: {humedad['value']}")
        print("  Temperatura:")
        print(f"    Hora: {hora.temperatura['hora']}, Valor: {hora.temperatura['value']}")
        print("  Sensación Térmica:")
        print(f"    Hora: {hora.sensTermica['hora']}, Valor: {hora.sensTermica['value']}")
        print("\n")
