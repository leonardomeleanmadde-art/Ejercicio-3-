import streamlit as st
import math
import matplotlib.pyplot as plt
import numpy as np

# Configuración
st.set_page_config(page_title="Diseño Inverso M/M/1", layout="centered")

st.title("📊 Diseño Inverso M/M/1")
st.markdown("Cálculo de la capacidad mínima (μ) para cumplir un nivel de servicio.")

# Inputs
lambda_rate = st.number_input("Tasa de llegada λ (clientes/hora)", min_value=0.1, value=30.0)
wq_minutes = st.number_input("Tiempo máximo en cola Wq (minutos)", min_value=0.1, value=2.0)

# Convertir a horas
wq_hours = wq_minutes / 60

if st.button("Calcular"):

    try:
        # Ecuación cuadrática
        a = 1
        b = -lambda_rate
        c = -(lambda_rate / wq_hours)

        discriminant = b**2 - 4*a*c

        if discriminant < 0:
            st.error("No existe solución real.")
        else:
            mu = (-b + math.sqrt(discriminant)) / (2*a)
            mu_practico = math.ceil(mu)

            # Validación de estabilidad
            if mu_practico <= lambda_rate:
                st.error("El sistema no es estable (μ ≤ λ).")
            else:
                # Métricas
                rho = lambda_rate / mu_practico
                Lq = (lambda_rate**2) / (mu_practico * (mu_practico - lambda_rate))
                L = lambda_rate / (mu_practico - lambda_rate)
                W = 1 / (mu_practico - lambda_rate)
                Wq_calc = lambda_rate / (mu_practico * (mu_practico - lambda_rate))

                # Conversión
                W_min = W * 60
                Wq_min = Wq_calc * 60

                # RESULTADOS
                st.subheader("📌 Resultados")

                col1, col2 = st.columns(2)

                col1.metric("μ mínimo teórico", f"{mu:.2f}")
                col1.metric("μ recomendado", f"{mu_practico}")
                col1.metric("Utilización (ρ)", f"{rho:.3f}")

                col2.metric("Lq (cola)", f"{Lq:.3f}")
                col2.metric("L (sistema)", f"{L:.3f}")
                col2.metric("W total (min)", f"{W_min:.2f}")

                # VALIDACIÓN
                st.subheader("✅ Validación")

                if Wq_min <= wq_minutes:
                    st.success(f"Wq = {Wq_min:.2f} min → Cumple el objetivo")
                else:
                    st.error(f"Wq = {Wq_min:.2f} min → No cumple")

                # -------- GRÁFICA 1 --------
                st.subheader("📈 Sensibilidad: Wq vs μ")

                mu_values = np.linspace(lambda_rate + 0.1, mu_practico + 30, 100)
                Wq_values = (lambda_rate / (mu_values * (mu_values - lambda_rate))) * 60

                fig1, ax1 = plt.subplots()
                ax1.plot(mu_values, Wq_values)
                ax1.axhline(y=wq_minutes)
                ax1.axvline(x=mu_practico)

                ax1.set_xlabel("μ (capacidad)")
                ax1.set_ylabel("Wq (min)")
                ax1.set_title("Tiempo de espera vs capacidad")

                st.pyplot(fig1)
                plt.close(fig1)  # 🔴 CLAVE para evitar errores

                # -------- GRÁFICA 2 --------
                st.subheader("📊 Utilización del sistema")

                rho_values = lambda_rate / mu_values

                fig2, ax2 = plt.subplots()
                ax2.plot(mu_values, rho_values)
                ax2.axhline(y=1)

                ax2.set_xlabel("μ")
                ax2.set_ylabel("ρ")
                ax2.set_title("Utilización vs capacidad")

                st.pyplot(fig2)
                plt.close(fig2)  # 🔴 CLAVE

                # INTERPRETACIÓN
                st.subheader("📌 Interpretación técnica")

                st.write(
                    "El sistema requiere una capacidad significativamente mayor que la tasa de llegada "
                    "para cumplir niveles estrictos de servicio. A medida que μ se acerca a λ, "
                    "los tiempos de espera crecen de forma no lineal."
                )

    except Exception as e:
        st.error(f"Error en el cálculo: {e}")