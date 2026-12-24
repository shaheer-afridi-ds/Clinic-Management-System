-- Ar Raheem AURA. MySQL 8.0.16+ / InnoDB / utf8mb4.
-- Reference export; use Flask migrations for installation.


CREATE TABLE doctor (
	full_name VARCHAR(255) NOT NULL, 
	specialty VARCHAR(255), 
	qualification VARCHAR(255), 
	registration_number VARCHAR(255), 
	phone VARCHAR(255), 
	email VARCHAR(255), 
	consultation_fee NUMERIC(12, 2) NOT NULL, 
	room_number VARCHAR(255), 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (registration_number), 
	CONSTRAINT doctor_fee CHECK (consultation_fee >= 0)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE employee (
	employee_number VARCHAR(255) NOT NULL, 
	full_name VARCHAR(255) NOT NULL, 
	job_title VARCHAR(255), 
	department VARCHAR(255), 
	phone VARCHAR(255), 
	email VARCHAR(255), 
	address TEXT, 
	emergency_contact VARCHAR(255), 
	hire_date DATE, 
	employment_type VARCHAR(255), 
	base_monthly_salary NUMERIC(12, 2) NOT NULL, 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (employee_number), 
	CONSTRAINT employee_salary CHECK (base_monthly_salary >= 0)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE lab_test (
	test_code VARCHAR(255) NOT NULL, 
	test_name VARCHAR(255) NOT NULL, 
	category VARCHAR(255), 
	specimen_requirement VARCHAR(255), 
	sample_volume VARCHAR(255), 
	container_type VARCHAR(255), 
	preparation_instructions TEXT, 
	testing_method VARCHAR(255), 
	expected_turnaround_time VARCHAR(255), 
	standard_fee NUMERIC(12, 2) NOT NULL, 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (test_code), 
	CONSTRAINT lab_fee CHECK (standard_fee >= 0)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE medicine (
	generic_name VARCHAR(255) NOT NULL, 
	brand_name VARCHAR(255), 
	strength VARCHAR(255), 
	dosage_form VARCHAR(255), 
	stock_unit VARCHAR(255), 
	manufacturer VARCHAR(255), 
	category VARCHAR(255), 
	storage_instructions TEXT, 
	prescription_required BOOL, 
	selling_price NUMERIC(12, 2) NOT NULL, 
	reorder_level INTEGER, 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT medicine_price_stock CHECK (selling_price >= 0 AND reorder_level >= 0)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE patient (
	mrn VARCHAR(255) NOT NULL, 
	full_name VARCHAR(255) NOT NULL, 
	date_of_birth DATE, 
	gender VARCHAR(255), 
	phone VARCHAR(255), 
	email VARCHAR(255), 
	address TEXT, 
	emergency_contact_name VARCHAR(255), 
	emergency_contact_phone VARCHAR(255), 
	registration_date DATETIME, 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (mrn)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_patient_full_name ON patient (full_name);


CREATE TABLE `role` (
	name VARCHAR(255) NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (name)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE ultrasound_type (
	scan_code VARCHAR(255) NOT NULL, 
	scan_name VARCHAR(255) NOT NULL, 
	body_region VARCHAR(255), 
	preparation_instructions TEXT, 
	expected_duration INTEGER, 
	standard_fee NUMERIC(12, 2) NOT NULL, 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (scan_code), 
	CONSTRAINT scan_fee CHECK (standard_fee >= 0)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE lab_test_parameter (
	lab_test_id INTEGER NOT NULL, 
	parameter_name VARCHAR(255) NOT NULL, 
	result_type VARCHAR(255), 
	unit VARCHAR(255), 
	display_order INTEGER, 
	active BOOL NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(lab_test_id) REFERENCES lab_test (id) ON DELETE RESTRICT
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE medicine_batch (
	medicine_id INTEGER NOT NULL, 
	batch_number VARCHAR(255) NOT NULL, 
	manufacturing_date DATE, 
	expiry_date DATE NOT NULL, 
	supplier_name VARCHAR(255), 
	supplier_contact VARCHAR(255), 
	purchase_invoice_number VARCHAR(255), 
	received_date DATE, 
	storage_location VARCHAR(255), 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT batch_identity UNIQUE (medicine_id, batch_number), 
	FOREIGN KEY(medicine_id) REFERENCES medicine (id) ON DELETE RESTRICT, 
	CONSTRAINT batch_dates CHECK (manufacturing_date IS NULL OR expiry_date >= manufacturing_date)
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_medicine_batch_expiry_date ON medicine_batch (expiry_date);


CREATE TABLE pharmacy_sale (
	receipt_number VARCHAR(255) NOT NULL, 
	patient_id INTEGER, 
	sale_date DATETIME, 
	status VARCHAR(255) NOT NULL, 
	posted_at DATETIME, 
	notes TEXT, 
	request_key VARCHAR(255) NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (receipt_number), 
	FOREIGN KEY(patient_id) REFERENCES patient (id) ON DELETE RESTRICT, 
	UNIQUE (request_key), 
	CONSTRAINT sale_state CHECK (status IN ('draft','posted'))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE user_account (
	employee_id INTEGER NOT NULL, 
	username VARCHAR(255) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	active BOOL NOT NULL, 
	last_login DATETIME, 
	failed_login_count INTEGER NOT NULL, 
	locked_until DATETIME, 
	password_changed_at DATETIME, 
	deactivated_at DATETIME, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (employee_id), 
	FOREIGN KEY(employee_id) REFERENCES employee (id) ON DELETE RESTRICT, 
	UNIQUE (username)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE appointment (
	booking_number VARCHAR(255) NOT NULL, 
	patient_id INTEGER NOT NULL, 
	doctor_id INTEGER NOT NULL, 
	booking_date DATETIME, 
	scheduled_start DATETIME NOT NULL, 
	scheduled_end DATETIME NOT NULL, 
	appointment_type VARCHAR(255), 
	reason TEXT, 
	priority VARCHAR(255), 
	status VARCHAR(255) NOT NULL, 
	cancellation_reason VARCHAR(255), 
	booked_by INTEGER, 
	check_in_time DATETIME, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT appointment_duration CHECK (scheduled_end > scheduled_start), 
	UNIQUE (booking_number), 
	FOREIGN KEY(patient_id) REFERENCES patient (id) ON DELETE RESTRICT, 
	FOREIGN KEY(doctor_id) REFERENCES doctor (id) ON DELETE RESTRICT, 
	FOREIGN KEY(booked_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT appointment_state CHECK (status IN ('scheduled','checked_in','completed','cancelled'))
)ENGINE=InnoDB CHARSET=utf8mb4

;

CREATE INDEX ix_appointment_scheduled_start ON appointment (scheduled_start);

CREATE INDEX ix_appointment_doctor_id ON appointment (doctor_id);


CREATE TABLE audit_event (
	actor_id INTEGER, 
	action VARCHAR(255) NOT NULL, 
	entity VARCHAR(255) NOT NULL, 
	record_id INTEGER NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(actor_id) REFERENCES user_account (id) ON DELETE RESTRICT
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE expense (
	expense_date DATE NOT NULL, 
	category VARCHAR(255) NOT NULL, 
	description TEXT NOT NULL, 
	payee_name VARCHAR(255), 
	payee_contact VARCHAR(255), 
	amount NUMERIC(12, 2) NOT NULL, 
	currency VARCHAR(3), 
	method VARCHAR(255) NOT NULL, 
	invoice_number VARCHAR(255), 
	receipt_file VARCHAR(255), 
	cost_centre VARCHAR(255), 
	recorded_by INTEGER, 
	approved_by INTEGER, 
	notes TEXT, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT paid_non_salary_expense CHECK (amount > 0 AND category NOT IN ('salary','salaries','payroll')), 
	FOREIGN KEY(recorded_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(approved_by) REFERENCES user_account (id) ON DELETE RESTRICT
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE pharmacy_sale_item (
	sale_id INTEGER NOT NULL, 
	batch_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	unit_selling_price NUMERIC(12, 2) NOT NULL, 
	discount_amount NUMERIC(12, 2) NOT NULL, 
	tax_amount NUMERIC(12, 2) NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT valid_sale_item CHECK (quantity > 0 AND unit_selling_price >= 0 AND discount_amount >= 0 AND tax_amount >= 0 AND quantity * unit_selling_price >= discount_amount), 
	FOREIGN KEY(sale_id) REFERENCES pharmacy_sale (id) ON DELETE RESTRICT, 
	FOREIGN KEY(batch_id) REFERENCES medicine_batch (id) ON DELETE RESTRICT
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE salary_payment (
	employee_id INTEGER NOT NULL, 
	salary_month VARCHAR(7) NOT NULL, 
	period_start DATE NOT NULL, 
	period_end DATE NOT NULL, 
	base_amount NUMERIC(12, 2) NOT NULL, 
	allowances NUMERIC(12, 2) NOT NULL, 
	overtime_amount NUMERIC(12, 2) NOT NULL, 
	deductions NUMERIC(12, 2) NOT NULL, 
	payment_date DATETIME, 
	method VARCHAR(255) NOT NULL, 
	reference VARCHAR(255), 
	recorded_by INTEGER, 
	approved_by INTEGER, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT one_salary_per_month UNIQUE (employee_id, salary_month), 
	CONSTRAINT positive_net_salary CHECK (base_amount + allowances + overtime_amount - deductions >= 0), 
	FOREIGN KEY(employee_id) REFERENCES employee (id) ON DELETE RESTRICT, 
	FOREIGN KEY(recorded_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(approved_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT salary_components CHECK (base_amount >= 0 AND allowances >= 0 AND overtime_amount >= 0 AND deductions >= 0 AND period_end >= period_start)
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE user_roles (
	user_id INTEGER NOT NULL, 
	role_id INTEGER NOT NULL, 
	PRIMARY KEY (user_id, role_id), 
	FOREIGN KEY(user_id) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(role_id) REFERENCES `role` (id) ON DELETE RESTRICT
)

;


CREATE TABLE stock_movement (
	batch_id INTEGER NOT NULL, 
	sale_item_id INTEGER, 
	occurred_at DATETIME, 
	movement_type VARCHAR(255) NOT NULL, 
	quantity_change INTEGER NOT NULL, 
	unit_purchase_cost NUMERIC(12, 2), 
	reason VARCHAR(255) NOT NULL, 
	reference_number VARCHAR(255), 
	recorded_by INTEGER, 
	approved_by INTEGER, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT nonzero_movement CHECK (quantity_change <> 0), 
	FOREIGN KEY(batch_id) REFERENCES medicine_batch (id) ON DELETE RESTRICT, 
	UNIQUE (sale_item_id), 
	FOREIGN KEY(sale_item_id) REFERENCES pharmacy_sale_item (id) ON DELETE RESTRICT, 
	FOREIGN KEY(recorded_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(approved_by) REFERENCES user_account (id) ON DELETE RESTRICT
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE visit (
	patient_id INTEGER NOT NULL, 
	doctor_id INTEGER NOT NULL, 
	appointment_id INTEGER, 
	visit_date DATETIME, 
	symptoms TEXT, 
	diagnosis TEXT, 
	clinical_notes TEXT, 
	temperature NUMERIC(5, 2), 
	blood_pressure VARCHAR(255), 
	pulse INTEGER, 
	weight NUMERIC(6, 2), 
	consultation_fee NUMERIC(12, 2) NOT NULL, 
	follow_up_date DATE, 
	status VARCHAR(255) NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(patient_id) REFERENCES patient (id) ON DELETE RESTRICT, 
	FOREIGN KEY(doctor_id) REFERENCES doctor (id) ON DELETE RESTRICT, 
	UNIQUE (appointment_id), 
	FOREIGN KEY(appointment_id) REFERENCES appointment (id) ON DELETE RESTRICT, 
	CONSTRAINT visit_state CHECK (consultation_fee >= 0 AND status IN ('active','completed'))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE lab_order (
	order_number VARCHAR(255) NOT NULL, 
	visit_id INTEGER NOT NULL, 
	lab_test_id INTEGER NOT NULL, 
	requesting_doctor_id INTEGER NOT NULL, 
	request_date DATETIME, 
	priority VARCHAR(255), 
	clinical_notes TEXT, 
	charged_fee NUMERIC(12, 2) NOT NULL, 
	assigned_technician INTEGER, 
	status VARCHAR(255) NOT NULL, 
	cancellation_reason VARCHAR(255), 
	completion_date DATETIME, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (order_number), 
	FOREIGN KEY(visit_id) REFERENCES visit (id) ON DELETE RESTRICT, 
	FOREIGN KEY(lab_test_id) REFERENCES lab_test (id) ON DELETE RESTRICT, 
	FOREIGN KEY(requesting_doctor_id) REFERENCES doctor (id) ON DELETE RESTRICT, 
	FOREIGN KEY(assigned_technician) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT lab_order_state CHECK (charged_fee >= 0 AND status IN ('requested','completed','cancelled'))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE ultrasound_order (
	order_number VARCHAR(255) NOT NULL, 
	visit_id INTEGER NOT NULL, 
	ultrasound_type_id INTEGER NOT NULL, 
	requesting_doctor_id INTEGER NOT NULL, 
	request_date DATETIME, 
	priority VARCHAR(255), 
	clinical_indication TEXT, 
	scheduled_time DATETIME, 
	assigned_operator INTEGER, 
	charged_fee NUMERIC(12, 2) NOT NULL, 
	status VARCHAR(255) NOT NULL, 
	cancellation_reason VARCHAR(255), 
	completion_date DATETIME, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (order_number), 
	FOREIGN KEY(visit_id) REFERENCES visit (id) ON DELETE RESTRICT, 
	FOREIGN KEY(ultrasound_type_id) REFERENCES ultrasound_type (id) ON DELETE RESTRICT, 
	FOREIGN KEY(requesting_doctor_id) REFERENCES doctor (id) ON DELETE RESTRICT, 
	FOREIGN KEY(assigned_operator) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT scan_order_state CHECK (charged_fee >= 0 AND status IN ('requested','completed','cancelled'))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE bill (
	bill_number VARCHAR(255) NOT NULL, 
	visit_id INTEGER, 
	sale_id INTEGER, 
	lab_order_id INTEGER, 
	ultrasound_order_id INTEGER, 
	issue_date DATETIME, 
	due_date DATE, 
	subtotal NUMERIC(12, 2) NOT NULL, 
	discount_amount NUMERIC(12, 2) NOT NULL, 
	tax_amount NUMERIC(12, 2) NOT NULL, 
	final_amount NUMERIC(12, 2) NOT NULL, 
	currency VARCHAR(3) NOT NULL, 
	status VARCHAR(255) NOT NULL, 
	issued_by INTEGER, 
	void_reason VARCHAR(255), 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT exactly_one_source CHECK ((CASE WHEN visit_id IS NULL THEN 0 ELSE 1 END + CASE WHEN sale_id IS NULL THEN 0 ELSE 1 END + CASE WHEN lab_order_id IS NULL THEN 0 ELSE 1 END + CASE WHEN ultrasound_order_id IS NULL THEN 0 ELSE 1 END) = 1), 
	CONSTRAINT bill_arithmetic CHECK (subtotal >= 0 AND discount_amount >= 0 AND tax_amount >= 0 AND final_amount >= 0 AND final_amount = subtotal - discount_amount + tax_amount), 
	UNIQUE (bill_number), 
	UNIQUE (visit_id), 
	FOREIGN KEY(visit_id) REFERENCES visit (id) ON DELETE RESTRICT, 
	UNIQUE (sale_id), 
	FOREIGN KEY(sale_id) REFERENCES pharmacy_sale (id) ON DELETE RESTRICT, 
	UNIQUE (lab_order_id), 
	FOREIGN KEY(lab_order_id) REFERENCES lab_order (id) ON DELETE RESTRICT, 
	UNIQUE (ultrasound_order_id), 
	FOREIGN KEY(ultrasound_order_id) REFERENCES ultrasound_order (id) ON DELETE RESTRICT, 
	FOREIGN KEY(issued_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT bill_state CHECK (status IN ('issued','void') AND currency = 'PKR')
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE lab_report (
	lab_order_id INTEGER NOT NULL, 
	report_number VARCHAR(255) NOT NULL, 
	version_number INTEGER NOT NULL, 
	result_summary TEXT, 
	interpretation TEXT, 
	report_file VARCHAR(255), 
	status VARCHAR(255) NOT NULL, 
	prepared_by INTEGER, 
	prepared_at DATETIME, 
	verified_by INTEGER, 
	verified_at DATETIME, 
	released_at DATETIME, 
	amendment_reason VARCHAR(255), 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT lab_version UNIQUE (lab_order_id, version_number), 
	FOREIGN KEY(lab_order_id) REFERENCES lab_order (id) ON DELETE RESTRICT, 
	UNIQUE (report_number), 
	FOREIGN KEY(prepared_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(verified_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT lab_report_state CHECK (version_number > 0 AND status IN ('draft','verified','released','amended'))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE specimen (
	lab_order_id INTEGER NOT NULL, 
	barcode VARCHAR(255) NOT NULL, 
	specimen_type VARCHAR(255), 
	collection_site VARCHAR(255), 
	container VARCHAR(255), 
	volume VARCHAR(255), 
	collected_at DATETIME, 
	collected_by INTEGER, 
	received_at DATETIME, 
	received_by INTEGER, 
	`condition` VARCHAR(255), 
	storage_location VARCHAR(255), 
	status VARCHAR(255) NOT NULL, 
	rejection_reason VARCHAR(255), 
	disposal_date DATE, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(lab_order_id) REFERENCES lab_order (id) ON DELETE RESTRICT, 
	UNIQUE (barcode), 
	FOREIGN KEY(collected_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(received_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT specimen_state CHECK (status IN ('pending','collected','received','accepted','rejected') AND (status <> 'rejected' OR rejection_reason IS NOT NULL))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE ultrasound_report (
	ultrasound_order_id INTEGER NOT NULL, 
	report_number VARCHAR(255) NOT NULL, 
	version_number INTEGER NOT NULL, 
	scan_date DATETIME, 
	operator INTEGER, 
	findings TEXT, 
	measurements_summary TEXT, 
	impression TEXT, 
	study_link VARCHAR(255), 
	report_file VARCHAR(255), 
	prepared_by INTEGER, 
	verified_by INTEGER, 
	verified_at DATETIME, 
	released_at DATETIME, 
	status VARCHAR(255) NOT NULL, 
	amendment_reason VARCHAR(255), 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT ultrasound_version UNIQUE (ultrasound_order_id, version_number), 
	FOREIGN KEY(ultrasound_order_id) REFERENCES ultrasound_order (id) ON DELETE RESTRICT, 
	UNIQUE (report_number), 
	FOREIGN KEY(operator) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(prepared_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	FOREIGN KEY(verified_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	CONSTRAINT scan_report_state CHECK (version_number > 0 AND status IN ('draft','verified','released','amended'))
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE lab_result (
	report_id INTEGER NOT NULL, 
	parameter_id INTEGER NOT NULL, 
	specimen_id INTEGER, 
	numeric_result NUMERIC(16, 5), 
	text_result TEXT, 
	unit VARCHAR(255), 
	reference_range VARCHAR(255), 
	abnormal_flag VARCHAR(255), 
	critical_flag BOOL, 
	testing_method VARCHAR(255), 
	analyser_identifier VARCHAR(255), 
	tested_by INTEGER, 
	tested_at DATETIME, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT result_parameter UNIQUE (report_id, parameter_id), 
	CONSTRAINT one_result_value CHECK ((numeric_result IS NOT NULL) <> (text_result IS NOT NULL)), 
	FOREIGN KEY(report_id) REFERENCES lab_report (id) ON DELETE RESTRICT, 
	FOREIGN KEY(parameter_id) REFERENCES lab_test_parameter (id) ON DELETE RESTRICT, 
	FOREIGN KEY(specimen_id) REFERENCES specimen (id) ON DELETE RESTRICT, 
	FOREIGN KEY(tested_by) REFERENCES user_account (id) ON DELETE RESTRICT
)ENGINE=InnoDB CHARSET=utf8mb4

;


CREATE TABLE payment (
	bill_id INTEGER NOT NULL, 
	receipt_number VARCHAR(255) NOT NULL, 
	payment_date DATETIME, 
	amount NUMERIC(12, 2) NOT NULL, 
	method VARCHAR(255) NOT NULL, 
	transaction_reference VARCHAR(255), 
	received_by INTEGER, 
	notes TEXT, 
	request_key VARCHAR(255) NOT NULL, 
	id INTEGER NOT NULL AUTO_INCREMENT, 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	created_by INTEGER, 
	updated_by INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT positive_payment CHECK (amount > 0), 
	FOREIGN KEY(bill_id) REFERENCES bill (id) ON DELETE RESTRICT, 
	UNIQUE (receipt_number), 
	FOREIGN KEY(received_by) REFERENCES user_account (id) ON DELETE RESTRICT, 
	UNIQUE (request_key)
)ENGINE=InnoDB CHARSET=utf8mb4

;