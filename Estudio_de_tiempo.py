import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(page_title="Analista de Tiempos - Métodos 2", layout="wide")

st.title("⏱️ Registro de Estudio de Tiempos")
st.subheader("Módulo de Análisis de Observaciones")

if 'observaciones' not in st.session_state:
    st.session_state.observaciones = []

# SECCIÓN DE ENTRADA DE DATOS 
with st.sidebar:
    st.header("Configuración")
    tiempo_est_min = st.number_input("Tiempo establecido para la actividad (minutos)", min_value=0.1, value=2.0)
    tiempo_est_seg = tiempo_est_min * 60

    st.divider()
    st.write("### Nueva Observación")
    t_activo = st.number_input("Tiempo Activo (seg)", min_value=0.0, step=0.1, format="%.3f")
    t_ocio = st.number_input("Tiempo Ocio (seg)", min_value=0.0, step=0.1, format="%.3f")
    
    if st.button("Añadir Observación"):
        nueva_obs = {
            "ID": f"obs{len(st.session_state.observaciones) + 1}",
            "Tiempo Activo": t_activo,
            "Tiempo Ocio": t_ocio,
            "Total": t_activo + t_ocio
        }
        st.session_state.observaciones.append(nueva_obs)
        st.rerun()

    if st.button("Limpiar Datos"):
        st.session_state.observaciones = []
        st.rerun()

# PROCESAMIENTO Y VISUALIZACIÓN
if st.session_state.observaciones:
    df = pd.DataFrame(st.session_state.observaciones)
    
    # PASO 1: CÁLCULOS
    total_activo = df["Tiempo Activo"].sum()
    total_ocio = df["Tiempo Ocio"].sum()
    tiempo_cronometrado_total = total_activo + total_ocio
    
    promedio_activo = df["Tiempo Activo"].mean()
    promedio_ocio = df["Tiempo Ocio"].mean()
    promedio_total = df["Total"].mean()
    
    eficiencia = ((tiempo_est_seg - tiempo_cronometrado_total) / tiempo_est_seg) * 100

    # PASO 2: GRÁFICOS
    # 1. GRÁFICO DE EFICIENCIA
    fig_meta = go.Figure()
    
    fig_meta.add_trace(go.Bar(
        x=["Realidad"], 
        y=[tiempo_cronometrado_total],
        name="Tiempo Cronometrado",
        marker_color='red' if tiempo_cronometrado_total > tiempo_est_seg else 'green' 
    ))
    
    fig_meta.add_shape(
        type="line", line=dict(dash="dash", width=3, color="black"),
        x0=-0.5, x1=0.5, y0=tiempo_est_seg, y1=tiempo_est_seg
    )
    
    fig_meta.add_annotation(
        x=0, y=tiempo_est_seg, text=f"Meta: {tiempo_est_seg:.2f}s", 
        showarrow=False, yshift=10, font=dict(color="black", size=14) 
    )

    fig_meta.update_layout(
        title="Diferencia respecto a la Meta",
        yaxis_title="Segundos",
        showlegend=False,
        height=400
    )

    # 2. GRÁFICO DE EVOLUCIÓN
    fig_evol = px.line(df, x="ID", y="Total", title="Evolución de Tiempos", markers=True)
    
    # PASO 3: INTERFAZ DE USUARIO
    st.write("### Registro de Observaciones")
    st.dataframe(df, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Activo", f"{total_activo:.3f} s")
        st.metric("Promedio Activo", f"{promedio_activo:.3f} s")
    with col2:
        st.metric("Total Ocio", f"{total_ocio:.3f} s")
        st.metric("Promedio Ocio", f"{promedio_ocio:.3f} s")
    with col3:
        st.metric("Tiempo Cronometrado", f"{tiempo_cronometrado_total:.3f} s")
        st.metric("Promedio Total", f"{promedio_total:.3f} s")

    st.divider()
    
    color_eficiencia = "normal" if eficiencia > 0 else "inverse"
    st.metric("Eficiencia", f"{eficiencia:.2f}%", delta_color=color_eficiencia)
    
    # Mostrar graficos
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.plotly_chart(fig_meta, use_container_width=True)
    with col_g2:
        st.plotly_chart(fig_evol, use_container_width=True)

else:
    st.info("Aún no hay observaciones. Utiliza el panel de la izquierda para comenzar el registro.")