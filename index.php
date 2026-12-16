<?php
$tesseract = True;
if (isset($_POST['radioSelectOCR'])){
	$tesseract = $_POST['radioSelectOCR'] == 'Tesseract' ? True : False;
}
?>

<!DOCTYPE html>
<html>

<head>
	<title>Pembacaan Plat Nomor</title>
	<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet"
		integrity="sha384-EVSTQN3/azprG1Anm3QDgpJLIm9Nao0Yz1ztcQTwFspd3yD65VohhpuuCOmLASjC" crossorigin="anonymous">
	<style type="text/css">
		/* *{
			margin: 0px;
			padding: 0px;
			text-align: center;
		}
		#header{
			width: 100%;
			height: 15%;
			color: white;
			background-color: #424549;
			position: fixed;
			top: 0px;
		}
		#main{
			width: 100%;
			margin-top: 175px;
		}
		#footer{
			width: 100%;
			height: 5%;
			color: white;
			background-color: #424549;
			padding-top: 10px;
			position: fixed;
			bottom: 0px;
		}
		h2{
			position: relative;
			text-align: center;
			color: white;
			top: 50%;
			transform: translateY(-50%);
		}
		#content-top{
			padding-top: 20px;
			padding-bottom: 20px;
			width: 50%;
			border: 1px solid #CCCCCC;
			background-color: #F6F6F6;
			margin-left: auto;
			margin-right: auto;
			margin-top: 50px;
		}
		#content-main{
			width: 50%;
			border: 1px solid #CCCCCC;
			background-color: #FAFAFA;
			margin-left: auto;
			margin-right: auto;
			padding-top: 20px;
			padding-bottom: 20px;	
		}
		#content-result{
			width: 50%;
			margin-left: auto;
			margin-right: auto;		
			padding-top: 40px;
			padding-bottom: 100px;				
		}
		.foto{
			width: 50%;
		}		
		form input[type="file"]{
			font-size: 20px;
		}
		form input[type="submit"]{
			width: 96%;
			padding-left: 2%;
			padding-right: 2%;
			height: 50px;
			background-color: #3333F0;
			color: white;
			font-weight: bold;
			font-size: 20px;
		}		
		.plat{
			width: 60%;
			margin: 10px auto;
		} */
		.nomor {
			font: bold 36px "Courier New", monospace;
			background-color: white;
		}

		.hijau {
			color: #12A870;
		}

		.merah {
			color: #BB0000
		}

		li {
			display: inline-block;
			padding-left: 10px;
			padding-right: 10px;
			font-weight: bold;
		}

		input[type=radio] {
			width: 28px;
			height: 28px;
		}
	</style>
</head>

<body>
	<div id="header" class="text-center w-100 mt-5">
		<h1>Pembacaan Plat Nomor</h1>
	</div>

	<div class="container">
		<div id="main" class="card shadow border-0 mt-5 mb-5 rounded-3">
			<div id="content-top" class="card-header bg-secondary text-white text-center mt-3 mb-3">
				<h3>Upload Foto Kendaraan untuk Dibaca Platnya</h3>
			</div>
			<div id="content-main" class="card-body text-center">
				<form action="index.php" method="post" enctype="multipart/form-data">
					<div class="input-group mb-4">
						<input class="form-control" type="file" name="photo" accept="image/*" required>
					</div>
					<div class="input-group mb-4 d-flex justify-content-center">
						<div class="form-check-inline">
							<input class="form-check-input" type="radio" name="radioSelectOCR" id="tesseract"
								value="Tesseract" <?= $tesseract ? 'checked' : '' ?>>
							<label class="form-check-label fs-4" for="tesseract">
								Tesseract OCR (Default)
							</label>
						</div>
						<div class="form-check-inline">
							<input class="form-check-input" type="radio" name="radioSelectOCR" id="yolo" 
								value="YOLO" <?= !$tesseract ? 'checked' : '' ?>>
							<label class="form-check-label fs-4" for="yolo">
								YOLO OCR
							</label>
						</div>
					</div>
					<input type="submit" name="submit" value="Deteksi Plat"
						class="btn btn-primary btn-lg w-100 fw-bold">
				</form>
			</div>
		</div>

		<!-- PHP -->
		<?php
		// Cek venv dulu, kalau tidak ada pakai python global Windows
		$venv_python = __DIR__ . '\\.venv\\Scripts\\python.exe';
		$python = file_exists($venv_python) ? '"' . $venv_python . '"' : 'python';

		if (isset($_POST['submit'])) {
			set_time_limit(180);
			$photo = $_FILES['photo'] ?? null;
			$info = ($photo && $photo['error'] === UPLOAD_ERR_OK) ? getimagesize($photo['tmp_name']) : false;
			$tipe = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png'];

			if (!$info || !isset($tipe[$info[2]])) {
				echo "File yang di-<i>upload</i> bukan foto JPG atau PNG.";
			} else {
				if (!is_dir(__DIR__ . "/uploads"))
					mkdir(__DIR__ . "/uploads");
				$tujuan = "uploads/" . uniqid("foto_") . "." . $tipe[$info[2]];
				move_uploaded_file($photo['tmp_name'], __DIR__ . "/" . $tujuan);

				putenv('YOLO_CONFIG_DIR=' . sys_get_temp_dir());
				putenv('MPLCONFIGDIR=' . sys_get_temp_dir());

				if ($_POST['radioSelectOCR'] == 'YOLO') {
					$command = $python . ' "' . __DIR__ . '\\backend\\yolo_ocr.py" "' . __DIR__ . '/' . $tujuan . '" 2>&1';
					$output_asli = (string) shell_exec($command);
				} else {
					$command = $python . ' "' . __DIR__ . '\\backend\\cli.py" "' . __DIR__ . '/' . $tujuan . '" 2>&1';
					$output_asli = (string) shell_exec($command);
				}
				$hasil = json_decode($output_asli, true);

				if (!is_array($hasil)) {
					echo "Python gagal dijalankan.<br><br>";
					echo "<pre style='text-align:left; background:#ffecec; border:1px solid red; padding:15px; overflow-x:auto;'>"
						. htmlspecialchars($output_asli ?: "Output kosong! Periksa instalasi Python di PATH Windows.")
						. "</pre>";
					echo "<br><img class='foto w-100 mx-auto d-block' src='$tujuan'>";
				} else {
					echo '<div class="card shadow border-0 mt-5 mb-5 rounded-3">';
					echo '	<div id="content-top" class="card-header bg-primary text-white text-center mt-3 mb-3">';
					echo '		<div class="fs-3 fw-bold">Hasil Pembacaan Nomor Polisi</div>';
					echo '	</div>';
					echo '	<div id="content-main" class="card-body text-center mt-3 mb-3">';
					echo "	<img class='foto w-75 mx-auto d-block mb-3' src='" . $hasil['gambar'] . "'>";
					if (empty($hasil['plat'])) {
						echo "<p style='font-size: 24px;'>Plat tidak terdeteksi.</p>";
					}
					foreach ($hasil['plat'] as $i => $p) {
						$warna = $p['teks'] == 'Tidak terbaca' ? 'merah' : 'hijau';
						echo "<div class='card mb-3 border-3 rounded-3 w-75 mx-auto d-block'>";
						echo "	<div class='mt-1 mb-3 fs-4'>";
						echo "		Hasil OCR Nomor Registrasi #" . $i + 1 . ": ";
						echo "	</div>";
						echo "	<img class='plat mx-auto d-block mb-3 w-25' src='" . $p['crop'] . "'>";
						echo "	<div class='nomor $warna mb-3'><span>" . htmlspecialchars($p['teks']) . "</span></div>";
						echo "</div>";
					}
					echo '	</div>';
					echo '</div>';
				}
			}
		}
		?>
	</div><br><br>

	<footer
		class="bg-body-tertiary text-center mt-auto border-top py-2 bottom-0 bg-white p-3 end-0 position-fixed w-100 mt-5">
		<ul>
			<li>160423028 - Vincent Marvelino Pranoto</li>
			<li>160423030 - Leonardo Sanjaya</li>
			<li>160423085 - Steven Gunawan</li>
		</ul>
	</footer>

	<div id="footer">

	</div>
</body>

</html>