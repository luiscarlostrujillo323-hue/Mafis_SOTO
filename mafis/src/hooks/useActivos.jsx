import React, { useState, useEffect } from 'react'

const url = "http://localhost:5000/Activos"

export default function useActivos() {
    const [datos, setDatos] = useState([]);

    useEffect(() => {
        fetch(url)
        .then((res) => res.json())
        .then((data) => setDatos(data));
    }, []);

    return datos;
}

 
