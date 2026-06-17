CREATE TABLE IF NOT EXISTS productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    precio DECIMAL(10,2) NOT NULL,
    descripcion VARCHAR(255),
    categoria ENUM('chamoy','chocolate','fresas','otro') NOT NULL DEFAULT 'otro'
);

CREATE TABLE IF NOT EXISTS pedidos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre_cliente VARCHAR(100) NOT NULL,
    telefono VARCHAR(20) NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    estado ENUM('pendiente','preparando','listo','entregado','cancelado') DEFAULT 'pendiente',
    fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
    tiempo_estimado_min INT DEFAULT 25
);

CREATE TABLE IF NOT EXISTS pedido_detalle (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pedido_id INT NOT NULL,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL DEFAULT 1,
    precio_unitario DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

-- MANZANAS DE CHAMOY
INSERT INTO productos (nombre, precio, descripcion, categoria) VALUES
('Manzana chamoy original', 85, 'Cubierta de chamoy Meraki.', 'chamoy'),
('Manzana chamoy Manguitos', 95, 'Con manguitos.', 'chamoy'),
('Manzana chamoy Pica fresa', 95, 'Con pica fresa.', 'chamoy'),
('Manzana chamoy Skwinklote', 95, 'Con skwinklote.', 'chamoy'),
('Manzana chamoy Manchat', 95, 'Con manchat.', 'chamoy'),
('Manzana chamoy Xtremes', 105, 'Con Xtremes.', 'chamoy'),
('Manzana chamoy Skwinkles', 100, 'Con skwinkles.', 'chamoy'),
('Manzana chamoy Pulparindots', 95, 'Con pulparindots.', 'chamoy');

-- MANZANAS DE CHOCOLATE
INSERT INTO productos (nombre, precio, descripcion, categoria) VALUES
('Manzana chocolate original', 105, 'Cubierta de chocolate Meraki.', 'chocolate'),
('Manzana chocolate Conejito', 110, 'Con Conejito.', 'chocolate'),
('Manzana chocolate Oreo', 110, 'Con Oreo.', 'chocolate'),
('Manzana chocolate Nuez', 115, 'Con nuez.', 'chocolate'),
('Manzana chocolate Lotus', 115, 'Con Lotus.', 'chocolate'),
('Manzana chocolate M&Ms minis', 130, 'Con M&Ms minis.', 'chocolate'),
('Manzana chocolate Milkyway', 115, 'Con Milkyway.', 'chocolate'),
('Manzana chocolate Dubái', 155, 'Estilo Dubái con pistache.', 'chocolate'),
('Manzana chocolate doble chocolate', 130, 'Doble capa de chocolate.', 'chocolate');

-- FRESAS
INSERT INTO productos (nombre, precio, descripcion, categoria) VALUES
('Fresas con chocolate chicas', 90, 'Charola chica.', 'fresas'),
('Fresas con chocolate medianas', 125, 'Charola mediana.', 'fresas'),
('Fresas con chocolate grandes', 135, 'Charola grande.', 'fresas'),

('Fresas Dubái chicas', 135, 'Chicas con pistache, kataifi y chocolate.', 'fresas'),
('Fresas Dubái medianas', 215, 'Medianas estilo Dubái.', 'fresas'),
('Fresas Dubái grandes', 225, 'Grandes estilo Dubái.', 'fresas'),

('Fresas naturales chicas', 70, 'Chicas con un topping.', 'fresas'),
('Fresas naturales medianas', 85, 'Medianas con un topping.', 'fresas'),
('Fresas naturales grandes', 95, 'Grandes con un topping.', 'fresas'),

('Topping extra (2 toppings)', 10, 'Oreo, mazapán, almendra, granillo, Turín, nuez.', 'otro'),
('Topping especial de temporada', 15, 'Especial del mes.', 'otro'),
('Chocolate extra', 20, 'Chocolate adicional.', 'otro');
