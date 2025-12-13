import { useState, useEffect } from "react";

export default function Activos() {
  const [datos, setDatos] = useState([]);
  const [mostrarForm, setMostrarForm] = useState(false);
  const [form, setForm] = useState({
    id: null,
    nombreActivo: "",
    ubicacion: "",
    estado: "Activo",
  });

  // Cargar datos iniciales
  useEffect(() => {
    fetch("http://localhost:5000/Activos")
      .then((res) => res.json())
      .then((data) => setDatos(data))
      .catch((err) => console.error("ERROR FETCH:", err));
  }, []);

  // Crear un nuevo activo
  const nuevo = () => {
    setForm({ id: null, nombreActivo: "", ubicacion: "", estado: "Activo" });
    setMostrarForm(true);
  };

  // Editar un activo existente
  const editar = (activo) => {
    setForm({ ...activo });
    setMostrarForm(true);
  };

  // Guardar cambios o crear nuevo
  const guardar = async () => {
    if (!form.nombreActivo || !form.ubicacion) return alert("Completa los campos");

    const url = form.id
      ? `http://localhost:5000/Activos/${form.id}`
      : "http://localhost:5000/Activos";
    const method = form.id ? "PUT" : "POST";

    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form),
    });

    if (!res.ok) return alert("Error al guardar");

    // Actualizar la lista
    const nueva = await fetch("http://localhost:5000/Activos").then((r) => r.json());
    setDatos(nueva);
    setMostrarForm(false);
  };

  // Eliminar activo
  const borrar = async (id) => {
    if (!window.confirm("Confirmar eliminar este activo")) return;

    const res = await fetch(`http://localhost:5000/Activos/${id}`, { method: "DELETE" });
    if (!res.ok) return alert("Error al borrar");

    const nueva = await fetch("http://localhost:5000/Activos").then((r) => r.json());
    setDatos(nueva);
  };

  return (
    <>
      <h2 className="mb-3">Activos</h2>

      <button className="btn btn-primary mb-3" onClick={nuevo}>
        Nuevo Activo
      </button>

      {mostrarForm && (
        <div className="card mb-3">
          <div className="card-body">
            <h5>{form.id ? "Editar Activo" : "Crear Activo"}</h5>

            <input
              className="form-control mb-2"
              placeholder="Nombre del Activo"
              value={form.nombreActivo}
              onChange={(e) => setForm({ ...form, nombreActivo: e.target.value })}
            />

            <input
              className="form-control mb-2"
              placeholder="Ubicación"
              value={form.ubicacion}
              onChange={(e) => setForm({ ...form, ubicacion: e.target.value })}
            />

            <select
              className="form-select mb-2"
              value={form.estado}
              onChange={(e) => setForm({ ...form, estado: e.target.value })}
            >
              <option>Activo</option>
              <option>Inactivo</option>
            </select>

            <button className="btn btn-success btn-sm me-2" onClick={guardar}>
              Guardar
            </button>

            <button className="btn btn-secondary btn-sm" onClick={() => setMostrarForm(false)}>
              Cancelar
            </button>
          </div>
        </div>
      )}

      <table className="table table-striped">
        <thead>
          <tr>
            <th>ID</th>
            <th>Nombre</th>
            <th>Ubicación</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </thead>

        <tbody>
          {datos.map((activo) => (
            <tr key={activo.id}>
              <td>{activo.id}</td>
              <td>{activo.nombreActivo}</td>
              <td>{activo.ubicacion}</td>
              <td>{activo.estado}</td>
              <td>
                <button
                  className="btn btn-sm btn-outline-warning me-2"
                  onClick={() => editar(activo)}
                >
                  Editar
                </button>

                <button
                  className="btn btn-sm btn-outline-danger"
                  onClick={() => borrar(activo.id)}
                >
                  Borrar
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
