<?php

declare(strict_types=1);

namespace Controllers;

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use OpenApi\Generator as Generator;

use Services\AdminsServices as AdminsServices;
use Services\UsersServices as UsersServices;
use Services\LogsServices as LogsServices;
use Services\FirebaseServices as FirebaseServices;
use Services\CompaniesServices as CompaniesServices;
use Services\RoomsServices as RoomsServices;
use Services\ItemsServices as ItemsServices;
use Services\QRCodesServices as QRCodesServices;
use Services\TeamsServices as TeamsServices;
use Services\TasksServices as TasksServices;

define("MAIN_URL", $_ENV['MAIN_URL_BE']);

/**
 * @OA\Info(
 *     title="Inventory management system API",
 *     version="1.1.0",
 *     description="Complete API documentation for web based invetory system <br/> Documentation is based on `OAS 3.0` and API is running on `PHP 8.2`",
 *     @OA\Contact(
 *      	name="Developer",
 *      	email="stefanbvts@gmail.com"
 *     ),
 *     @OA\License(
 *     	   name="MIT",
 *         url="https://opensource.org/license/mit"
 *     ),
 * )
 * @OA\Server(
 *     url=MAIN_URL,
 *     description="Apache"
 * )
 *
 * @OA\SecurityScheme(
 *     securityScheme="bearerAuth",
 *     type="http",
 *     scheme="bearer",
 *     bearerFormat="JWT",
 *     description="Enter the Bearer Authorization string as follows: `Bearer Generated-JWT-Token`"
 * )
 *
 */
class WebAPIController
{
	private UsersServices $userServices;
	private AdminsServices $adminServices;
	private LogsServices $logServices;
	private FirebaseServices $firebaseServices;
	private CompaniesServices $companyServices;
	private RoomsServices $roomServices;
	private ItemsServices $itemServices;
	private QRCodesServices $qrCodesServices;
	private TeamsServices $teamsServices;
	private TasksServices $tasksServices;

	#region constructor
	public function __construct(UsersServices     $userServices,
								AdminsServices    $adminServices,
								LogsServices      $logServices,
								FirebaseServices  $firebaseServices,
								CompaniesServices $companyServices,
								RoomsServices     $roomServices,
								ItemsServices     $itemServices,
								QRCodesServices   $qrCodesServices,
								TeamsServices     $teamsServices,
								TasksServices     $tasksServices) {

		$this->userServices = $userServices;
		$this->adminServices = $adminServices;
		$this->logServices = $logServices;
		$this->firebaseServices = $firebaseServices;
		$this->companyServices = $companyServices;
		$this->roomServices = $roomServices;
		$this->itemServices = $itemServices;
		$this->qrCodesServices = $qrCodesServices;
		$this->teamsServices = $teamsServices;
		$this->tasksServices = $tasksServices;
	}
	#endregion


	#region Main
	public function index(Request $request, Response $response): Response
	{
		return $response
			->withHeader('Content-Type', 'text/html')
			->withHeader('Location' , '/dash/login/')
			->withStatus(302);
	}

	public function dashboard(Request $request, Response $response): Response
	{
		return $response
			->withHeader('Content-Type', 'text/html')
			->withHeader('Location' , '/dash/')
			->withStatus(302);
	}

	/**
	 * Live OpenAPI spec for Swagger UI, built from the annotations in src/, so the docs always
	 * match the running code. Rebuilding also refreshes the committed public/swagger/openapi.json.
	 */
	public function getOpenApiSpec(Request $request, Response $response): Response
	{
		$response->getBody()->write($this->buildOpenApiSpec());
		return $response
			->withHeader('Content-type', 'application/json')
			->withHeader('Cache-Control', 'no-cache');
	}

	/**
	 * Scanning src/ takes seconds, so public/swagger/openapi.json doubles as the cache: it is
	 * rebuilt only when a PHP file under src/ is newer than it, or when its server URL no longer
	 * matches MAIN_URL_BE. A request can't force a rebuild, only trigger one after the code changed.
	 */
	private function buildOpenApiSpec(): string
	{
		$srcDir = dirname(__DIR__);
		$latestChange = 0;
		$files = new \RecursiveIteratorIterator(new \RecursiveDirectoryIterator($srcDir, \FilesystemIterator::SKIP_DOTS));
		foreach ($files as $file) {
			if ($file->isFile() && $file->getExtension() === 'php')
				$latestChange = max($latestChange, $file->getMTime());
		}

		$specFile = dirname(__DIR__, 2) . '/public/swagger/openapi.json';
		clearstatcache(true, $specFile);
		// strictly newer: a source edit in the same second as the write still triggers a rebuild
		if (is_file($specFile) && filemtime($specFile) > $latestChange) {
			$cached = file_get_contents($specFile);
			$serverUrl = json_decode($cached, true)['servers'][0]['url'] ?? null;
			if ($serverUrl === $_ENV['MAIN_URL_BE'])
				return $cached;
		}

		$openapi = Generator::scan([$srcDir])->toJson();
		// serve the fresh spec even if the web server user can't write to public/swagger/
		if (is_writable(dirname($specFile)) && (!is_file($specFile) || is_writable($specFile)))
			file_put_contents($specFile, $openapi, LOCK_EX);
		return $openapi;
	}
	#endregion

	#region FirebaseStorage

	/**
	 * @OA\Get(
	 *     path="/api/files/{dir}/{file_name}",
	 *     operationId="getFileByName",
	 *     summary="Get a stored file by name",
	 *     description="Returns the public URL, size and content type of one file in the Firebase storage bucket. Pass the directory the file is in (for example userPictures) together with the file name. Separate subdirectories with a dash instead of a slash, e.g. qrCodes-RoomName for qrCodes/RoomName.",
	 *     tags={"FirebaseStorage"},
	 *     @OA\Parameter(
	 *         name="dir",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         name="file_name",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *            type="string"
	 *         )
	 *      ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getFileByName(Request $request, Response $response, array $args): Response
	{
		$dir = (string)$args['dir'];
		$fileName = (string)$args['file_name'];
		$resp = $this->firebaseServices->getFileByName($dir, $fileName);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/files/{dir}",
	 *     operationId="getAllFilesByDir",
	 *     summary="List files in a storage directory",
	 *     description="Returns the public URL, size and content type of every file in a Firebase storage directory, for example userPictures. Separate subdirectories with a dash instead of a slash, e.g. qrCodes-RoomName for qrCodes/RoomName.",
	 *     tags={"FirebaseStorage"},
	 *     @OA\Parameter(
	 *         name="dir",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string",
	 *     		   format="uri"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllFilesByDir(Request $request, Response $response, array $args): Response
	{
		$dir = (string)$args['dir'];
		$resp = $this->firebaseServices->getAllFilesByDir($dir);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *   path="/api/files",
	 *   operationId="uploadFile",
	 *   summary="Upload a file to storage",
	 *   description="Uploads a file to the Firebase storage bucket and saves its record (path, picture type, MIME type) to the database. Returns the file's public URL, name and new file id.",
	 *   tags={"FirebaseStorage"},
	 *   @OA\RequestBody(
	 *     required=true,
	 *     description="Create new file object and upload it to firebase <br/> You can read file you whish to upload with `fopen($file, r)` or `file_gets_content($file)`",
	 *     @OA\MediaType(
	 *       mediaType="application/json",
	 *       @OA\Schema(
	 *         type="object",
	 *         @OA\Property(
	 *           property="file",
	 *           type="string",
	 *           example="decoded-file"
	 *         ),
	 *         @OA\Property(
	 *           property="upload_options",
	 *           type="object",
	 *           @OA\Property(
	 *              property="file-type",
	 *              type="integer",
	 *              example=0
	 *           ),
	 *     		 @OA\Property(
	 *              property="dir",
	 *              type="string",
	 *              example="mydir/"
	 *           ),
	 *           @OA\Property(
	 *             property="name",
	 *             type="string",
	 *             example="name"
	 *           ),
	 *           @OA\Property(
	 *             property="type",
	 *             type="string",
	 *             example="mime/type"
	 *           ),
	 *           @OA\Property(
	 *             property="predefinedAcl",
	 *             type="string",
	 *             example="PUBLICREAD"
	 *           ),
	 *         ),
	 *       )
	 *     )
	 *   ),
	 *   @OA\Response(
	 *     response="200",
	 *     description="Successful response"
	 *   ),
	 *   security={{"bearerAuth": {}}}
	 * )
	 */
	public function uploadFile(Request $request, Response $response): Response
	{
		$requestFiles = (array)$request->getParsedBody();
		$resp = $this->firebaseServices->uploadFile($requestFiles['file'], $requestFiles['upload_options']);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/files/{dir}/{file_name}",
	 *     operationId="deleteFile",
	 *     summary="Delete a file from storage",
	 *     description="Deletes a file from the Firebase storage bucket. Returns 400 if the file does not exist. The file's database record is not removed. Separate subdirectories with a dash instead of a slash, e.g. qrCodes-RoomName for qrCodes/RoomName.",
	 *     tags={"FirebaseStorage"},
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="dir",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string",
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="file_name",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string",
	 *         )
	 *     ),
	 *     @OA\Response(
	 *        response=200,
	 *        description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function deleteFile(Request $request, Response $response, array $args): Response
	{
		$dir = (string)$args['dir'];
		$fileName = (string)$args['file_name'];
		$resp = $this->firebaseServices->deleteFileFromStorage($dir, $fileName);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/files/{dir}/{file_name}/download/{destination_dir}",
	 *     operationId="downloadFile",
	 *     summary="Download a stored file to the server",
	 *     description="Copies a file from the Firebase storage bucket to a directory on the API server's own disk. The file is not sent back to the caller. Separate subdirectories with a dash instead of a slash, e.g. qrCodes-RoomName for qrCodes/RoomName.",
	 *     tags={"FirebaseStorage"},
	 *     @OA\Parameter(
	 *         name="dir",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         name="file_name",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *            type="string"
	 *         )
	 *      ),
	 *      @OA\Parameter(
	 *          name="destination_dir",
	 *          in="path",
	 *          required=true,
	 *          @OA\Schema(
	 *             type="string"
	 *          )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function downloadFile(Request $request, Response $response, array $args): Response
	{
		$remoteDir = (string)$args['dir'];
		$fileName = (string)$args['file_name'];
		$destinationDir = (string)$args['destination_dir'];
		$resp = $this->firebaseServices->downloadFile($remoteDir, $fileName, $destinationDir);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region AccessLogs

	/**
	 * @OA\Post(
	 *     path="/api/logs/access",
	 *     operationId="logAccess",
	 *     summary="Record a login attempt",
	 *     description="Public. Saves an access-log entry: device type and user agent are detected from the request, plus IP address, referer, worker id, a success flag and an optional note. loginUser already logs every attempt, so call this only for attempts made elsewhere.",
	 *     tags={"Logs"},
	 *     @OA\RequestBody(
	 *         description="Log user access on login",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="isLoggedInSuccessfully",
	 *                     type="bool",
	 *                     example=true
	 *                 ),
	 *                 @OA\Property(
	 *                     property="workerId",
	 *                     type="integer",
	 *                     example="0"
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function logAccess(Request $request, Response $response): Response {
		$requestBody = (array)$request->getParsedBody();
		$resp = $this->logServices->logAccess(
			(int)filter_var($requestBody['isLoggedInSuccessfully'] ?? false, FILTER_VALIDATE_BOOLEAN),
			isset($requestBody['workerId']) ? (int)$requestBody['workerId'] : null,
			isset($requestBody['note']) ? (string)$requestBody['note'] : null
		);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/logs",
	 *     operationId="getAllLogs",
	 *     summary="List access logs",
	 *     description="Returns every recorded login attempt from the access log.",
	 *     tags={"Logs"},
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllLogs(Request $request, Response $response): Response
	{
		$resp = $this->logServices->GetAllLogs();
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region Users

	/**
	 * @OA\Post(
	 *     path="/api/users",
	 *     operationId="createUser",
	 *     summary="Create a user (admin)",
	 *     description="Admin endpoint. Creates a user account with a temporary password and emails the user a link to set their own password (see changeTempPassword). Returns 403 if the email is already taken.",
	 *     tags={"Users"},
	 *     @OA\RequestBody(
	 *         description="Create new user",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     				@OA\Property(
	 *                      property="worker_fname",
	 *                      type="string",
	 *                      example="string"
	 *                  ),
	 *     				@OA\Property(
	 *                       property="worker_lname",
	 *                       type="string",
	 *                       example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="worker_email",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="company_id",
	 *                     type="integer",
	 *                     example=0
	 *                  )
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function createUser(Request $request, Response $response): Response
	{
		$newUserData = (array)$request->getParsedBody();
		$resp = $this->userServices->createNewUser($newUserData);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/users",
	 *     operationId="getAllUsers",
	 *     summary="List all users (admin)",
	 *     description="Admin endpoint. Returns every user with their company and account status.",
	 *     tags={"Users"},
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllUsers(Request $request, Response $response): Response
	{
		$resp = $this->userServices->getAllUsers();
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/users/{worker_id}",
	 *     operationId="getSingleUser",
	 *     summary="Get a user's profile",
	 *     description="Returns the user's profile together with the list of companies. Returns 404 if the user does not exist.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getUserInfo(Request $request, Response $response, array $args): Response {
		$userId = (int)$args['worker_id'];
		$resp = $this->userServices->getUserInfo($userId);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/auth/register",
	 *     operationId="registerUser",
	 *     summary="Register a new account",
	 *     description="Public. Creates an inactive worker account and emails an activation link that is valid for one hour. Returns 403 if the email is already taken.",
	 *     tags={"Users"},
	 *     @OA\RequestBody(
	 *         description="Create new user account",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     				@OA\Property(
	 *                      property="firstName",
	 *                      type="string",
	 *                      example="string"
	 *                  ),
	 *     				@OA\Property(
	 *                       property="lastName",
	 *                       type="string",
	 *                       example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="email",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="password",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *     			  @OA\Property (
	 *                      property="phoneNumber",
	 *                      type="string",
	 *                      example="string"
	 *     			  )
	 *
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function registerUser(Request $request, Response $response): Response {
		$requestBody = (array)$request->getParsedBody();
		$newUser = $this->userServices->registerUser($requestBody);
		$response->getBody()->write(json_encode($newUser));
		return $response
			->withHeader('Content-type', 'application/json')
			->withStatus(200);

	}

	/**
	 * @OA\Post(
	 *     path="/api/auth/login",
	 *     operationId="loginUser",
	 *     summary="Log in as a worker or employer",
	 *     description="Public. Checks email and password and returns a JWT to send as the bearer token on protected endpoints. Returns 401 for wrong credentials and 403 if the account is not activated. Every attempt is written to the access log.",
	 *     tags={"Users"},
	 *     @OA\RequestBody(
	 *         description="Enter user email and password",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="email",
	 *                     type="string",
	 *                     example="example@email.com"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="password",
	 *                     type="string",
	 *                     example="Your password"
	 *                 ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *         description="Not found"
	 *     ),
	 *     @OA\Response(
	 *         response=401,
	 *         description="Wrong credentials"
	 *      ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function loginUser(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$authUser = $this->userServices->loginUser($requestBody);

		$response->getBody()->write(json_encode($authUser));
		return $response
			->withHeader('Content-Type', 'application/json')
			->withStatus(200);
	}

	/**
	 * @OA\Post(
	 *     path="/api/auth/forgot-password",
	 *     operationId="sendPasswordResetEmail",
	 *     summary="Send a password reset email",
	 *     description="Public. Emails the user a link to the frontend's change-password page with a reset token valid for one hour. Returns 404 if no user has that email.",
	 *     tags={"Users"},
	 *     @OA\RequestBody(
	 *         description="Provide user email",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="email",
	 *                     type="string",
	 *                     example="example@email.com"
	 *                 ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *         description="Not found"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function sendPasswordResetMail(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$resetMail = $this->userServices->sendPasswordResetMail($requestBody['email']);
		$response->getBody()->write(json_encode($resetMail));
		return $response
			->withHeader('Content-type', 'application/json')
			->withStatus(200);
	}

	/**
	 * @OA\Get(
	 *     path="/api/auth/activate/{token}",
	 *     operationId="activateUserAccount",
	 *     summary="Activate an account from the email link",
	 *     description="Public. Opened from the activation email: activates the account if the token is still valid, otherwise deletes the expired registration, then redirects (302) to the frontend login page with the result. Do not run it from Swagger, since the response is a redirect.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="token",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function activateUserAccount(Request $request, Response $response, array $args): Response
	{
		$token = $args['token'];
		$actResponse = $this->userServices->activateUser($token);
		return $response
			->withHeader("Location", "{$_ENV['MAIN_URL_FE']}/login?status=$actResponse")
			->withStatus(302);
	}

	/**
	 * @OA\Put(
	 *     path="/api/users/{worker_id}/profile",
	 *     operationId="updateUser",
	 *     summary="Update own profile",
	 *     description="Updates the logged-in user's personal data and returns the updated user.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over worker_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Update user informations",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			     property="worker_id",
	 *     				 type="int",
	 *     				 example="0"
	 *     			   ),
	 *                 @OA\Property(
	 *                     property="phone_number",
	 *                     type="string",
	 *                     example="+12345"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="company_id",
	 *                     type="int",
	 *                     example="0"
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function updateUserData(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['worker_id'] = (int)$args['worker_id'];
		$updatedUser = $this->userServices->updateUserData($requestBody);
		$response->getBody()->write(json_encode($updatedUser));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *   path="/api/users/{worker_id}/pictures",
	 *   operationId="uploadUserPicture",
	 *   summary="Upload a profile picture",
	 *   description="Uploads a profile picture to Firebase storage (userPictures/) and links it to the user. Any previous picture is deleted from storage and the database. Send the image as the multipart form field user_image.",
	 *   tags={"Users"},
	 *   @OA\Parameter(
	 *     name="worker_id",
	 *     in="path",
	 *     required=true,
	 *     @OA\Schema(
	 *       type="integer"
	 *     )
	 *   ),
	 *   @OA\RequestBody(
	 *     required=true,
	 *     description="File body",
	 *     @OA\MediaType(
	 *       mediaType="multipart/form-data",
	 *       @OA\Schema(
	 *         type="object",
	 *         @OA\Property(
	 *           property="user_image",
	 *           type="string",
	 *           format="base64"
	 *         )
	 *       )
	 *     )
	 *   ),
	 *   @OA\Response(
	 *     response="200",
	 *     description="Successful response"
	 *   ),
	 *   security={{"bearerAuth": {}}}
	 * )
	 */
	public function uploadUserPicture(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		$files = $request->getUploadedFiles();
		$resp = $this->userServices->uploadUserImage($files, $worker_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/users/{worker_id}/pictures/{picture_name}",
	 *     operationId="deleteUserPicture",
	 *     summary="Delete a profile picture",
	 *     description="Permanently deletes the user's profile picture from Firebase storage and the database. Returns 404 if the picture was not found.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="worker_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="picture_name",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="string",
	 *         )
	 *     ),
	 *     @OA\Response(
	 *        response=200,
	 *        description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function deleteUserPicture(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		$userPicture = (string)$args['picture_name'];
		$resp = $this->userServices->deleteUserPicture($worker_id, $userPicture);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/auth/reset-password",
	 *     operationId="resetPassword",
	 *     summary="Reset password with an emailed token",
	 *     description="Public. Sets a new password using the token from the password reset email. Returns 404 if the token is invalid or no longer active.",
	 *     tags={"Users"},
	 *     @OA\RequestBody(
	 *         description="Reset password from email",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="hash",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="newPassword",
	 *                     type="string",
	 *                     example="string"
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function resetPassword(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$actResponse = $this->userServices->resetPassword($requestBody['hash'], $requestBody['newPassword']);
		$response->getBody()->write(json_encode($actResponse));
		return $response
			->withHeader("Content-type", "application/json");
	}

	/**
	 * @OA\Put(
	 *     path="/api/users/{worker_id}/password",
	 *     operationId="setNewPassword",
	 *     summary="Change password",
	 *     description="Changes the user's password after checking the current one. Returns 401 if the current password is wrong and 404 if the user does not exist.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over worker_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="This endpoint servers as a option for loged user to reset password",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     				@OA\Property(
	 *                      property="worker_id",
	 *                      type="int",
	 *                      example="0"
	 *                  ),
	 *                 @OA\Property(
	 *                     property="old_password",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="new_password",
	 *                     type="string",
	 *                     example="string"
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function setNewPassword(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['worker_id'] = (int)$args['worker_id'];
		$resp = $this->userServices->setNewPassword($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Put(
	 *     path="/api/auth/temp-password",
	 *     operationId="changeTempPassword",
	 *     summary="Replace a temporary password",
	 *     description="Public. For accounts created by an admin: replaces the temporary password from the invitation email with a new one and activates the account.",
	 *     tags={"Users"},
	 *     @OA\RequestBody(
	 *         description="Endpoint for chaning temp password that has been set for user (employer) by admin",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     				@OA\Property(
	 *                      property="worker_id",
	 *                      type="int",
	 *                      example="0"
	 *                  ),
	 *                 @OA\Property(
	 *                     property="oldPassword",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="newPassword",
	 *                     type="string",
	 *                     example="string"
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function changeTempPassword(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$resp = $this->userServices->changeTempPassword($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/users/{worker_id}/ban",
	 *     operationId="banUser",
	 *     summary="Ban a user (admin)",
	 *     description="Admin endpoint. Deactivates the user's account so they can no longer log in, and emails them a ban notice. The account is kept; revokeUserAccess restores it.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         description="ID of user to ban",
	 *         in="path",
	 *         name="worker_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *        response=200,
	 *        description="Success"
	 *      ),
	 *      @OA\Response(
	 *        response=404,
	 *        description="User not found"
	 *      ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function banUser(Request $request, Response $response, array $args): Response {
		$worker_id = (int)$args['worker_id'];
		$resp = $this->userServices->banUser($worker_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/users/{worker_id}/unban",
	 *     operationId="revokeUserAccess",
	 *     summary="Lift a user's ban (admin)",
	 *     description="Admin endpoint. Reactivates the account of a banned user.",
	 *     tags={"Users"},
	 *		@OA\Parameter(
	 *          description="ID of user to revoke ban",
	 *          in="path",
	 *          name="worker_id",
	 *          required=true,
	 *          @OA\Schema(
	 *              type="integer",
	 *              format="int64"
	 *          )
	 *      ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *     	   description="User not found"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function revokeUserAccess(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		$resp = $this->userServices->revokeUserAccess($worker_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Put(
	 *     path="/api/users/{worker_id}",
	 *     operationId="updateUserByAdmin",
	 *     summary="Update a user (admin)",
	 *     description="Admin endpoint. Updates another user's account information.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over worker_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="New company information",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                   @OA\Property (
	 *                     property="company_id",
	 *                     type="int",
	 *                     example=0
	 *                   ),
	 *                 @OA\Property(
	 *                     property="worker_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property(
	 *                      property="worker_fname",
	 *                      type="string",
	 *                      example="Name"
	 *                  ),
	 *                 @OA\Property(
	 *                     property="worker_lname",
	 *                     type="string",
	 *                     example="Last"
	 *                  ),
	 *                 @OA\Property(
	 *                      property="role",
	 *                      type="string",
	 *                      example="role"
	 *                   ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *     	   description="User not found"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function updateUserByAdmin(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['worker_id'] = (int)$args['worker_id'];
		$resp = $this->userServices->updateUserByAdmin($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Put(
	 *     path="/api/users/{worker_id}/current-task/{task_id}",
	 *     operationId="enrollUserToTask",
	 *     summary="Enroll a worker in a task",
	 *     description="Assigns the worker to the task and emails them about it. A worker can be in only one task at a time; if they already are, nothing changes and the response says so.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         name="task_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *            type="integer"
	 *         )
	 *      ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function enrollUserToTask(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		$task_id = (int)$args['task_id'];
		$reps = $this->userServices->enrollUserToTask($worker_id, $task_id);
		$response->getBody()->write(json_encode($reps));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/users/{worker_id}/current-task",
	 *     operationId="removeUserFromTask",
	 *     summary="Remove a worker from their task",
	 *     description="Clears the worker's current task assignment.",
	 *     tags={"Users"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function removeUserFromTask(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		$resp = $this->userServices->removeUserFromTask($worker_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region Companies

	/**
	 * @OA\Post(
	 *     path="/api/companies",
	 *     operationId="addCompany",
	 *     summary="Add a company",
	 *     description="Creates a new company.",
	 *     tags={"Companies"},
	 *     @OA\RequestBody(
	 *         description="Create new company",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     				@OA\Property(
	 *                      property="company_name",
	 *                      type="string",
	 *                      example="string"
	 *                  ),
	 *     				@OA\Property(
	 *                       property="company_mail",
	 *                       type="string",
	 *                       example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="company_state",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="company_address",
	 *                     type="string",
	 *                     example="string"
	 *                 )
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function addCompany(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$newCompany = $this->companyServices->addNewCompany($requestBody);
		$response->getBody()->write(json_encode($newCompany));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/companies",
	 *     operationId="getAllCompanies",
	 *     summary="List all companies",
	 *     description="Returns every company, including deactivated ones.",
	 *     tags={"Companies"},
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllCompanies(Request $request, Response $response): Response
	{
		$resp = $this->companyServices->getAllCompanies();
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/companies/{company_id}",
	 *     operationId="getCompanyById",
	 *     summary="Get a company by id",
	 *     description="Not implemented yet: the endpoint reads company_id but currently returns an empty response body.",
	 *     tags={"Companies"},
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="company_id",
	 *         required=true,
	 *         @OA\Schema(type="integer")
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getCompanyById(Request $request, Response $response, array $args): Response
	{
		$companyId = (int)$args['company_id'];
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Put(
	 *     path="/api/companies/{company_id}",
	 *     operationId="updateCompany",
	 *     summary="Update a company",
	 *     description="Updates a company's details.",
	 *     tags={"Companies"},
	 *     @OA\Parameter(
	 *         name="company_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over company_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Update company information",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			     property="company_id",
	 *     				 type="int",
	 *     				 example="0"
	 *     			   ),
	 *                 @OA\Property(
	 *                     property="company_name",
	 *                     type="string",
	 *                     example="NameCo"
	 *                 ),
	 *                 @OA\Property(
	 *                      property="company_mail",
	 *                      type="string",
	 *                      example="officecompany@domain.com"
	 *                  ),
	 *                 @OA\Property(
	 *                     property="company_state",
	 *                     type="string",
	 *                     example="USA"
	 *                  ),
	 *                 @OA\Property(
	 *                      property="company_address",
	 *                      type="string",
	 *                      example="Address 1"
	 *                   ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function updateCompany(Request $request, Response $response, array $args): Response
	{
		$newCompanyData = (array)$request->getParsedBody();
		$newCompanyData['company_id'] = (int)$args['company_id'];
		$resp = $this->companyServices->updateCompany($newCompanyData);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/companies/{company_id}",
	 *     operationId="deleteCompany",
	 *     summary="Deactivate a company",
	 *     description="Soft delete: marks the company inactive and keeps its data. restoreCompany brings it back.",
	 *     tags={"Companies"},
	 *     @OA\Parameter(
	 *         description="ID of company to delete",
	 *         in="path",
	 *         name="company_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *         description="Company not found"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function deleteCompany(Request $request, Response $response, array $args): Response
	{
		$company_id = (int)$args['company_id'];
		$resp = $this->companyServices->deleteCompany($company_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/companies/{company_id}/restore",
	 *     operationId="restoreCompany",
	 *     summary="Restore a deactivated company (admin)",
	 *     description="Admin endpoint. Reactivates a company that was deactivated with deleteCompany.",
	 *     tags={"Companies"},
	 *	   @OA\Parameter(
	 *    		description="ID of company that needs to be restored",
	 *          in="path",
	 *          name="company_id",
	 *          required=true,
	 *          @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *     	   description="Company not found"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function restoreCompany(Request $request, Response $response, array $args): Response
	{
		$company_id = (int)$args['company_id'];
		$resp = $this->companyServices->restoreCompany($company_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region Rooms

	/**
	 * @OA\Post(
	 *     path="/api/rooms",
	 *     operationId="addRoom",
	 *     summary="Add a room",
	 *     description="Creates a room in a company.",
	 *     tags={"Rooms"},
	 *     @OA\RequestBody(
	 *         description="Create new room",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     				@OA\Property(
	 *                      property="company_id",
	 *                      type="integer",
	 *                      example=0
	 *                  ),
	 *     				@OA\Property(
	 *                       property="room_name",
	 *                       type="string",
	 *                       example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="room_number",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property(
	 *                     property="room_description",
	 *                     type="string",
	 *                     example="string"
	 *                 )
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function addRoom(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$resp = $this->roomServices->addNewRoom($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');

	}

	/**
	 * @OA\Get(
	 *     path="/api/rooms",
	 *     operationId="getAllRooms",
	 *     summary="List all rooms",
	 *     description="Returns every room across all companies.",
	 *     tags={"Rooms"},
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllRooms(Request $request, Response $response): Response
	{
		$resp = $this->roomServices->getAllRooms();
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/companies/{company_id}/rooms",
	 *     operationId="getAllRoomsByCompanyId",
	 *     summary="List a company's rooms",
	 *     description="Returns all rooms that belong to the given company.",
	 *     tags={"Rooms"},
	 *     @OA\Parameter(
	 *         name="company_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllRoomsByCompanyId(Request $request, Response $response, array $args): Response
	{
		$company_id = (int)$args['company_id'];
		$resp = $this->roomServices->getAllRoomsByCompanyId($company_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/rooms/{room_id}",
	 *     operationId="deleteRoom",
	 *     summary="Delete a room",
	 *     description="Marks the room inactive and permanently deletes all of its tasks, including their scanned items. Workers enrolled in those tasks are unassigned. Use checkRoomForActiveTasks first.",
	 *     tags={"Rooms"},
	 *     @OA\Parameter(
	 *         description="ID of room to be deleted",
	 *         in="path",
	 *         name="room_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *        response=200,
	 *        description="Success"
	 *      ),
	 *      @OA\Response(
	 *        response=404,
	 *        description="Room not found"
	 *      ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function deleteRoom(Request $request, Response $response, array $args): Response
	{
		$room_id = (int)$args['room_id'];
		$resp = $this->roomServices->deleteRoom($room_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Put(
	 *     path="/api/rooms/{room_id}",
	 *     operationId="updateRoom",
	 *     summary="Update a room",
	 *     description="Updates a room's details. Returns 404 if the room was not found.",
	 *     tags={"Rooms"},
	 *     @OA\Parameter(
	 *         name="room_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over room_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Update room information",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			     property="room_id",
	 *     				 type="integer",
	 *     				 example=0
	 *     			   ),
	 *     			   @OA\Property(
	 *                     property="room_name",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="room_number",
	 *                     type="integer",
	 *                     example=123
	 *                 ),
	 *                 @OA\Property(
	 *                     property="room_description",
	 *                     type="string",
	 *                     example="string"
	 *                  ),
	 *                  @OA\Property(
	 *                     property="isActive",
	 *                     type="integer",
	 *                     example=1
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function updateRoom(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['room_id'] = (int)$args['room_id'];
		$resp = $this->roomServices->updateRoom($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/rooms/{room_id}/has-active-tasks",
	 *     operationId="checkRoomForActiveTasks",
	 *     summary="Check a room for active tasks",
	 *     description="Returns doesHaveActiveTasks: true if the room has at least one active task. Use it before deleting a room.",
	 *     tags={"Rooms"},
	 *     @OA\Parameter(
	 *         name="room_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function checkRoomForActiveTasks(Request $request, Response $response, array $args): Response
	{
		$room_id = (int)$args['room_id'];
		$resp = $this->roomServices->checkIfRoomHasActiveTasks($room_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region Items

	/**
	 * @OA\Get(
	 *     path="/api/rooms/{room_id}/items",
	 *     operationId="getItemsByRoom",
	 *     summary="List items in a room",
	 *     description="Returns all items in the given room.",
	 *     tags={"Items"},
	 *     @OA\Parameter(
	 *        name="room_id",
	 *        in="path",
	 *        required=true,
	 *        @OA\Schema(
	 *           type="string"
	 *        )
	 *      ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getItemsByRoom(Request $request, Response $response, array $args): Response
	{
		$room_id = (int)$args['room_id'];
		$resp = $this->itemServices->getItemsByRoom($room_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/items",
	 *     operationId="createNewItems",
	 *     summary="Create items, optionally with QR codes",
	 *     description="Creates one or more items in a room. When item_quantity is above 1, names are built from name_pattern plus a random suffix and serial numbers get an index appended. When with_qrcodes is true, a QR code is generated for each item and uploaded to Firebase storage under qrCodes/(room name)/.",
	 *     tags={"Items"},
	 *     @OA\RequestBody(
	 *         description="Create new items or one single item",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			       property="generate_options",
	 *     				   type="object",
	 *           			@OA\Property(
	 *                       	property="item_quantity",
	 *                       	type="integer",
	 *                       	example=0
	 *                   	),
	 *                   	@OA\Property(
	 *                      	property="name_pattern",
	 *                      	type="string",
	 *                      	example="myitem1"
	 *                    	),
	 *                    	@OA\Property(
	 *                      	property="with_qrcodes",
	 *                      	type="boolean",
	 *                      	example=false
	 *                    ),
	 *     			   ),
	 *     			   @OA\Property (
	 *     			       property="item",
	 * 					   type="object",
	 *     				   @OA\Property(
	 *                        property="room_id",
	 *                        type="integer",
	 *                        example=0
	 *                     ),
	 *          		   @OA\Property(
	 *                        property="item_name",
	 *                        type="string",
	 *                        example="string"
	 *                     ),
	 *               	   @OA\Property(
	 *                        property="country_of_origin",
	 *                        type="string",
	 *                        example="EN"
	 *                     ),
	 *                     @OA\Property(
	 *                        property="serial_no",
	 *                        type="string",
	 *                        example="string"
	 *                     ),
	 *     			   )
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function createNewItems(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$resp = $this->itemServices->createNewItems($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Put(
	 *     path="/api/items/{item_id}",
	 *     operationId="updateItem",
	 *     summary="Update an item",
	 *     description="Updates an item's details. Returns 404 if the item was not found.",
	 *     tags={"Items"},
	 *     @OA\Parameter(
	 *         name="item_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over item_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Update item information",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *          	  @OA\Property (
	 *                   property="item_id",
	 *                   type="integer",
	 *                   example=0
	 *                 ),
	 *     			   @OA\Property (
	 *     			     property="item_name",
	 *     				 type="string",
	 *     				 example="string"
	 *     			   ),
	 *     			   @OA\Property(
	 *                     property="country_of_origin",
	 *                     type="string",
	 *                     example="EN"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="serial_no",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function updateItem(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['item_id'] = (int)$args['item_id'];
		$resp = $this->itemServices->updateItem($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/items/{item_id}",
	 *     operationId="deleteItem",
	 *     summary="Delete an item",
	 *     description="Permanently deletes the item and its QR code (database record and Firebase file). Returns 400 if the item does not exist or its room has an active inventory task.",
	 *     tags={"Items"},
	 *     @OA\Parameter(
	 *         description="ID of item to be deleted",
	 *         in="path",
	 *         name="item_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *        response=200,
	 *        description="Success"
	 *      ),
	 *           @OA\Response(
	 *         response=400,
	 *         description="Item is in active inventory process"
	 *       ),
	 *      @OA\Response(
	 *        response=404,
	 *        description="Item not found"
	 *      ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function deleteItem(Request $request, Response $response, array $args): Response
	{
		$item_id = (int)$args['item_id'];
		$resp = $this->itemServices->deleteItem($item_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/items/{item_id}/scan",
	 *     operationId="scanItem",
	 *     summary="Submit a scanned item",
	 *     description="Records an item as scanned within a task, with an optional note and photo. Send multipart form data; an image in the field item_image is uploaded to Firebase storage (reports/). Call checkScannedQRCode first.",
	 *     tags={"Items"},
	 *     @OA\Parameter(
	 *         name="item_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over item_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Insert scanned item",
	 *         @OA\MediaType(
	 *             mediaType="multipart/form-data",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			       property="item_id",
	 *     				   type="integer",
	 *     				   example=0
	 *     			   ),
	 *          	   @OA\Property (
	 *                     property="worker_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property (
	 *                     property="task_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *          	   @OA\Property (
	 *                     property="note",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property (
	 *                     property="state",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *     			   @OA\Property (
	 *     			       property="item_image",
	 *     				   type="string",
	 *     				   format="base64",
	 *     				   example="string"
	 *     			  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function scanItem(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['item_id'] = (int)$args['item_id'];
		$requestFiles = $request->getUploadedFiles();
		$resp = $this->itemServices->scanItem($requestBody, $requestFiles);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region QRCodes

	/**
	 * @OA\Post(
	 *     path="/api/qr-codes",
	 *     operationId="generateQRCodes",
	 *     summary="Generate QR codes for items",
	 *     description="Generates a PNG QR code for each given item (encoding room_id, item_id and item_name) and uploads it to Firebase storage under qrCodes/(saveToDir). With forSingleItem true the code is attached to the item right away; otherwise the generated codes are returned.",
	 *     tags={"QRCodes"},
	 *     @OA\RequestBody(
	 *         description="Create QR codes, upload them to firebase storage and save info in database <br/> Note that `amount` of desired qr codes and amount of `qrcode_data` needs to be equal<br/><br/>`Note` if `forSingleItem` is set to true, that means that user wants to generate qr code for one item that has no qr code",
	 *     	   required=true,
	 *     @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     		       @OA\Property(
	 *     		           property="forSingleItem",
	 *     			       type="bool",
	 *     				   example=false,
	 *     		       ),
	 *     			   @OA\Property(
	 *     			       property="qrcode_options",
	 *     				   type="object",
	 *     				   @OA\Property(
	 *                       	property="saveToDir",
	 *                       	type="string",
	 *                       	example="myRoom1_27-07-2024/"
	 *                   	),
	 *                  	@OA\Property(
	 *                      	property="amount",
	 *                      	type="integer",
	 *                      	example=1
	 *                  	),
	 *     			   ),
	 *     			   @OA\Property(
	 *     			       property="qrcode_data",
	 * 					   type="array",
	 *     				   @OA\Items(
	 *     				       	@OA\Property(
	 *                            	property="room_id",
	 *                            	type="integer",
	 *                            	example=1
	 *                        	),
	 *                       	@OA\Property(
	 *                            	property="item_id",
	 *                            	type="integer",
	 *                            	example=1
	 *                        	),
	 *                          @OA\Property(
	 *                              property="item_name",
	 *                              type="string",
	 *                              example="string"
	 *                           ),
	 *     				   ),
	 *     				   example={{
	 *     				       "room_id": 1,
	 *     					   "item_id": 1,
	 *     					   "item_name": "string"
	 *     				   },
	 *     				   {
	 *                         "room_id": 2,
	 *                         "item_id": 2,
	 *                         "item_name": "string"
	 *                     },},
	 *     			   ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function generateQRCode(Request $request, Response $response): Response
	{
		$reqBody = (array)$request->getParsedBody();
		$resp = $this->qrCodesServices->generateQRCode($reqBody, $reqBody['forSingleItem']);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/qr-codes/scan-check",
	 *     operationId="checkScannedQRCode",
	 *     summary="Check whether a scan is allowed",
	 *     description="Validates a QR scan before the item form is shown: the worker must be enrolled in the given task, the room must be active, the task must not be finished and the item must not already be scanned in it. Returns 200 if the scan is allowed, otherwise 403 (401 for an inactive room) with the reason.",
	 *     tags={"QRCodes"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="query",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         name="room_id",
	 *         in="query",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         name="task_id",
	 *         in="query",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         name="item_id",
	 *         in="query",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=403,
	 *         description="Forbbiden"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function checkScannedQRCode(Request $request, Response $response): Response
	{
		$reqBody = $request->getQueryParams();
		$resp = $this->qrCodesServices->checkScannedQRCode($reqBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region Teams

	/**
	 * @OA\Get(
	 *     path="/api/companies/{company_id}/active-workers",
	 *     operationId="getActiveWorkersInCompany",
	 *     summary="List active workers in a company",
	 *     description="Returns the company's active accounts with the worker role, with contact details and profile picture. Use it to pick team members.",
	 *     tags={"Teams"},
	 *     @OA\Parameter(
	 *         name="company_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getActiveWorkersInCompany(Request $request, Response $response, array $args): Response
	{
		$company_id = (int)$args['company_id'];
		$resp = $this->teamsServices->getActiveWorkers($company_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/companies/{company_id}/teams",
	 *     operationId="getAllTeams",
	 *     summary="List a company's teams",
	 *     description="Returns all teams in the given company.",
	 *     tags={"Teams"},
	 *     @OA\Parameter(
	 *         name="company_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllTeamsInCompany(Request $request, Response $response, array $args): Response
	{
		$company_id = (int)$args['company_id'];
		$resp = $this->teamsServices->getAllTeams($company_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/teams/{team_id}/members",
	 *     operationId="getTeamMembers",
	 *     summary="List a team's members",
	 *     description="Returns the members of the given team.",
	 *     @OA\Parameter(
	 *         name="team_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     tags={"Teams"},
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getTeamMembers(Request $request, Response $response, array $args): Response
	{
		$team_id = (int)$args['team_id'];
		$resp = $this->teamsServices->getTeamMembers($team_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/teams",
	 *     operationId="createNewTeam",
	 *     summary="Create a team",
	 *     description="Creates a team in a company and adds the given workers to it. Fails if a team with the same name already exists; workers already in the team are skipped.",
	 *     tags={"Teams"},
	 *     @OA\RequestBody(
	 *         description="Create new team for company",
	 *         required=true,
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="team_name",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="company_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property (
	 *                     property="worker_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property(
	 *                     property="workers_ids",
	 *                     type="array",
	 *                     example={0, 1, 2},
	 *                     @OA\Items(
	 *                         type="integer",
	 *                         example=0
	 *                     )
	 *                 )
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function createNewTeam(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$resp = $this->teamsServices->createNewTeam($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/teams/{team_id}/members",
	 *     operationId="addTeamMembers",
	 *     summary="Add members to a team",
	 *     description="Adds workers to an existing team. A team can have at most 5 members; returns 400 if the request would exceed that.",
	 *     tags={"Teams"},
	 *     @OA\Parameter(
	 *         name="team_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over team_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Add new workers to exsisting team",
	 *         required=true,
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="team_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property(
	 *                     property="workers_ids",
	 *                     type="array",
	 *                     example={0, 1, 2},
	 *                     @OA\Items(
	 *                         type="integer",
	 *                         example=0
	 *                     )
	 *                 )
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function addTeamMembers(Request $request, Response $response, array $args): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$requestBody['team_id'] = (int)$args['team_id'];
		$resp = $this->teamsServices->addTeamMembers($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/teams/{team_id}/members/{team_member_id}",
	 *     operationId="removeTeamMemberFromTeam",
	 *     summary="Remove a member from a team",
	 *     description="Removes one member from the team. Returns 404 if the member was not found.",
	 *     tags={"Teams"},
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="team_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="team_member_id",
	 *         required=true,
	 *         @OA\Schema(
	 *            type="integer",
	 *            format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *       response=200,
	 *       description="Success"
	 *     ),
	 *     @OA\Response(
	 *       response=404,
	 *       description="Team member not found or already deleted"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function removeTeamMemberFromTeam(Request $request, Response $response, array $args): Response
	{
		$team_id = (int)$args['team_id'];
		$team_member_id = (int)$args['team_member_id'];
		$resp = $this->teamsServices->removeTeamMemberFromTeam($team_id, $team_member_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Delete(
	 *     path="/api/teams/{team_id}",
	 *     operationId="deleteTeam",
	 *     summary="Delete a team",
	 *     description="Permanently deletes the team and its member list. Returns 401 if the team has active tasks and 404 if it was not found.",
	 *     tags={"Teams"},
	 *     @OA\Parameter(
	 *         in="path",
	 *         name="team_id",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer",
	 *             format="int64"
	 *         )
	 *     ),
	 *     @OA\Response(
	 *       response=200,
	 *       description="Success"
	 *     ),
	 *     @OA\Response(
	 *       response=404,
	 *       description="Team not found or already deleted"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function deleteTeam(Request $request, Response $response, array $args): Response
	{
		$team_id = (int)$args['team_id'];
		$resp = $this->teamsServices->deleteTeam($team_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	#endregion

	#region Tasks

	/**
	 * @OA\Post(
	 *     path="/api/tasks",
	 *     operationId="addTask",
	 *     summary="Create a task",
	 *     description="Schedules an inventory task for a team in a room and emails every team member. The room must contain items, and the team cannot already have a task at the same start time. Creating the task marks the room active.",
	 *     tags={"Tasks"},
	 *     @OA\RequestBody(
	 *         description="Create new task",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			       property="team_id",
	 *     				   type="integer",
	 *     				   example=0
	 *     			   ),
	 *          	   @OA\Property (
	 *                     property="room_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property (
	 *                     property="start_date",
	 *                     type="string",
	 *     				   format="date-time",
	 *                     example="2017-07-21T17:32:28Z"
	 *                 ),
	 *          	   @OA\Property (
	 *                     property="worker_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property (
	 *                     property="note",
	 *                     type="string",
	 *                     example="string"
	 *                  ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function addTask(Request $request, Response $response): Response
	{
		$requestBody = (array)$request->getParsedBody();
		$resp = $this->tasksServices->addTask($requestBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/companies/{company_id}/tasks",
	 *     operationId="getAllTasksByCompany",
	 *     summary="List a company's tasks",
	 *     description="Returns all tasks in the given company.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="company_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllTasksByCompany(Request $request, Response $response, array $args): Response
	{
		$company_id = (int)$args['company_id'];
		$resp = $this->tasksServices->getAllTasksByCompany($company_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/tasks/{task_id}/status",
	 *     operationId="taskCurrentStatus",
	 *     summary="Get a task's progress",
	 *     description="Returns the task's progress: total items in its room, items scanned so far, completion percentage, start date and the list of scanned items.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="task_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function taskCurrentStatus(Request $request, Response $response, array $args): Response
	{
		$task_id = (int)$args['task_id'];
		$resp = $this->tasksServices->taskCurrentStatus($task_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/tasks/{task_id}/end",
	 *     operationId="endTask",
	 *     summary="End a task",
	 *     description="Saves the employer's closing summary for the task and emails it to every team member.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="task_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over task_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="End current task",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			       property="task_id",
	 *     				   type="integer",
	 *     				   example=0
	 *     			   ),
	 *          	   @OA\Property (
	 *                     property="task_summary",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *                 @OA\Property (
	 *                     property="status",
	 *                     type="boolean",
	 *                     example=true
	 *                 ),
	 *                 @OA\Property (
	 *                     property="employer",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function endTask(Request $request, Response $response, array $args): Response
	{
		$reqBody = (array)$request->getParsedBody();
		$reqBody['task_id'] = (int)$args['task_id'];
		$resp = $this->tasksServices->endTask($reqBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/users/{worker_id}/tasks",
	 *     operationId="getAllTasksForWorker",
	 *     summary="List a worker's active tasks",
	 *     description="Returns the active tasks of every team the worker belongs to.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getAllTasksForWorker(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		$resp = $this->tasksServices->getAllTasksForWorker($worker_id);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Post(
	 *     path="/api/tasks/{task_id}/archive",
	 *     operationId="archiveTask",
	 *     summary="Archive an ended task",
	 *     description="Copies the task's scanned items, with room, team and worker details, into the archive. Returns 404 if the task was not found or is already archived.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="task_id",
	 *         in="path",
	 *         required=true,
	 *         description="Takes precedence over task_id in the request body, which can be left out.",
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\RequestBody(
	 *         description="Archive tasks that are over",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *     			   @OA\Property (
	 *     			       property="task_id",
	 *     				   type="integer",
	 *     				   example=0
	 *     			   ),
	 *          	   @OA\Property (
	 *                     property="worker_id",
	 *                     type="integer",
	 *                     example=0
	 *                 ),
	 *                 @OA\Property (
	 *                     property="team_name",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *     			   @OA\Property (
	 *                     property="room_name",
	 *                     type="string",
	 *                     example="string"
	 *                 ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function archiveTask(Request $request, Response $response, array $args): Response
	{
		$reqBody = (array)$request->getParsedBody();
		$reqBody['task_id'] = (int)$args['task_id'];
		$resp = $this->tasksServices->archiveTask($reqBody);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}

	/**
	 * @OA\Get(
	 *     path="/api/users/{worker_id}/archived-tasks",
	 *     operationId="getArchivedTasksByUser",
	 *     summary="List archived tasks for a user",
	 *     description="Returns archive records based on the role in the JWT: worker gets the items they scanned, employer gets the tasks they archived, admin gets the whole archive. Workers and employers can only read their own archive (worker_id must be their own id); a role query parameter, if sent, is ignored.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="worker_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Response(response="200", description="An example resource"),
	 *     @OA\Response(response="403", description="worker_id is not the signed-in user's id"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function getArchivedTasksByUser(Request $request, Response $response, array $args): Response
	{
		$worker_id = (int)$args['worker_id'];
		// the role comes from the verified token, never from the request: ?role=admin used to return the whole archive
		$token = (array)$request->getAttribute('token');
		$role = (string)($token['role'] ?? '');
		if ($role !== 'admin' && $worker_id !== (int)($token['client_id'] ?? 0))
			$resp = [
				'status' => 403,
				'message' => 'Forbidden',
				'description' => 'You can only read your own archive',
			];
		else
			$resp = $this->tasksServices->getArchivedTasksByUser($worker_id, $role);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');

	}

	/**
	 * @OA\Post(
	 *     path="/api/tasks/reminders",
	 *     operationId="notifyUsersAboutUpcomingTask",
	 *     summary="Email reminders for upcoming tasks",
	 *     description="Public, meant to be called by a scheduler (cron). Emails a reminder to every member of each team whose task starts in the next 30 minutes (Europe/Belgrade time). Returns null when no task is coming up.",
	 *     tags={"Tasks"},
	 *     @OA\Response(response="200", description="An example resource"),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function notifyUsersAboutUpcomingTask(Request $request, Response $response): Response
	{
		$resp = $this->tasksServices->notifyUsersAboutUpcomingTasks();
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}


	/**
	 * @OA\Get(
	 *     path="/api/tasks/{task_id}/report",
	 *     operationId="generateTaskReport",
	 *     summary="Get a task report as PDF",
	 *     description="Renders the task's progress and scanned items, with the company's details, into a PDF and streams it inline. Employers (of the task's company) and admins only. Needs the JWT, so a plain link can't open it: fetch it with the Authorization header and open the PDF blob.",
	 *     tags={"Tasks"},
	 *     @OA\Parameter(
	 *         name="task_id",
	 *         in="path",
	 *         required=true,
	 *         @OA\Schema(
	 *             type="integer"
	 *         )
	 *     ),
	 *     @OA\Parameter(
	 *        name="company_id",
	 *        in="query",
	 *        required=true,
	 *        @OA\Schema(
	 *            type="integer"
	 *       )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=500,
	 *         description="Error"
	 *     ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function generateTaskReport(Request $request, Response $response, array $args): Response
	{
		$task_id = (int)$args['task_id'];
		$company_id = (int)($request->getQueryParams()['company_id'] ?? 0);
		$this->tasksServices->generateTaskReport($task_id, $company_id);
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

	#region Admins

	/**
	 * @OA\Post(
	 *     path="/api/auth/admin/login",
	 *     operationId="loginAdmin",
	 *     summary="Log in as an admin",
	 *     description="Public. Checks the admin username and password and returns a JWT with the admin role. Returns 401 for invalid credentials.",
	 *     tags={"Admins"},
	 *     @OA\RequestBody(
	 *         description="Authenticate admin",
	 *         @OA\MediaType(
	 *             mediaType="application/json",
	 *             @OA\Schema(
	 *                 type="object",
	 *                 @OA\Property(
	 *                     property="email",
	 *                     type="string",
	 *                     example="example@email.com"
	 *                 ),
	 *                 @OA\Property(
	 *                     property="password",
	 *                     type="string",
	 *                     example="Your password"
	 *                 ),
	 *             )
	 *         )
	 *     ),
	 *     @OA\Response(
	 *         response=200,
	 *         description="Success"
	 *     ),
	 *     @OA\Response(
	 *         response=404,
	 *         description="Not found"
	 *     ),
	 *     @OA\Response(
	 *         response=401,
	 *         description="Wrong credentials"
	 *      ),
	 *     security={{"bearerAuth": {}}}
	 * )
	 */
	public function loginAdmin(Request $request, Response $response): Response {
		$credentials = (array)$request->getParsedBody();
		$resp = $this->adminServices->loginAdmin($credentials);
		$response->getBody()->write(json_encode($resp));
		return $response
			->withHeader('Content-type', 'application/json');
	}
	#endregion

}