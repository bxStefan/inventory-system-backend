<?php

declare(strict_types=1);

use Slim\App as Slim;
use Controllers\WebAPIController as API;
use Repositories\AccessRepository;

/*
 * Route conventions:
 * - every path is lowercase, multi-word segments are kebab-case;
 * - resources are plural nouns and the HTTP method carries the action
 *   (GET read, POST create, PUT update, DELETE delete);
 * - ids go in the path, nested under their parent where the relationship is real;
 * - actions that are not plain CRUD are POST to a sub-path named for the action
 *   (/ban, /unban, /restore, /end, /archive, /scan, ...);
 * - authentication actions that work without a JWT live under /api/auth.
 * Auth gating for these paths is configured in app/config/config.php: every /api route outside
 * $ignorePath needs a valid JWT. Routes that only some roles may call also get a role check
 * from app/middleware/role.php ($admin, $employer); routes without one are open to any
 * signed-in role. Routes that touch company data also get $company (app/middleware/company.php):
 * every id in the request must belong to the caller's company. $self also requires a
 * {worker_id} in the path to be the caller's own id. Admins are allowed everywhere, since they
 * operate the system through Swagger UI. The login routes get $throttle
 * (app/middleware/throttle.php).
 */
return function (Slim $app) {

	#region Route middleware
	$role = require __DIR__ . '/../middleware/role.php';
	$admin = $role('admin');
	$employer = $role('admin', 'employer');

	$companyAccess = require __DIR__ . '/../middleware/company.php';
	$access = $app->getContainer()->get(AccessRepository::class);
	$company = $companyAccess($access);
	$self = $companyAccess($access, true);

	$loginThrottle = require __DIR__ . '/../middleware/throttle.php';
	$throttle = $loginThrottle(); // 429 after repeated failed logins
	#endregion

	#region Main
	// the admin panel is the static site in public/dash; these send old and bare URLs to it
	$app->get('/', [API::class, 'index']);
	$app->get('/login[/]', [API::class, 'index']);
	$app->get('/dashboard[/]', [API::class, 'dashboard']);
	$app->get('/openapi.json', [API::class, 'getOpenApiSpec']); // live spec loaded by Swagger UI
	#endregion

	#region Auth (public)
	$app->post('/api/auth/login', [API::class, 'loginUser'])->add($throttle);
	$app->post('/api/auth/admin/login', [API::class, 'loginAdmin'])->add($throttle);
	$app->post('/api/auth/register', [API::class, 'registerUser']);
	$app->get('/api/auth/activate/{token}', [API::class, 'activateUserAccount']);
	$app->post('/api/auth/forgot-password', [API::class, 'sendPasswordResetMail']);
	$app->post('/api/auth/reset-password', [API::class, 'resetPassword']);
	$app->put('/api/auth/temp-password', [API::class, 'changeTempPassword']);
	#endregion

	#region Users
	$app->get('/api/users', [API::class, 'getAllUsers'])->add($admin);
	$app->post('/api/users', [API::class, 'createUser'])->add($admin);
	$app->get('/api/users/{worker_id}', [API::class, 'getUserInfo'])->add($company);
	$app->put('/api/users/{worker_id}', [API::class, 'updateUserByAdmin'])->add($admin);
	$app->put('/api/users/{worker_id}/profile', [API::class, 'updateUserData'])->add($self);
	$app->put('/api/users/{worker_id}/password', [API::class, 'setNewPassword'])->add($self);
	$app->post('/api/users/{worker_id}/ban', [API::class, 'banUser'])->add($admin);
	$app->post('/api/users/{worker_id}/unban', [API::class, 'revokeUserAccess'])->add($admin);
	$app->post('/api/users/{worker_id}/pictures', [API::class, 'uploadUserPicture'])->add($self);
	$app->delete('/api/users/{worker_id}/pictures/{picture_name}', [API::class, 'deleteUserPicture'])->add($self);
	$app->put('/api/users/{worker_id}/current-task/{task_id}', [API::class, 'enrollUserToTask'])->add($company);
	$app->delete('/api/users/{worker_id}/current-task', [API::class, 'removeUserFromTask'])->add($company);
	$app->get('/api/users/{worker_id}/tasks', [API::class, 'getAllTasksForWorker'])->add($company);
	$app->get('/api/users/{worker_id}/archived-tasks', [API::class, 'getArchivedTasksByUser'])->add($company);
	#endregion

	#region Logs
	$app->get('/api/logs', [API::class, 'getAllLogs'])->add($admin);
	$app->post('/api/logs/access', [API::class, 'logAccess'])->add($admin);
	#endregion

	#region Files (Firebase storage)
	$app->post('/api/files', [API::class, 'uploadFile'])->add($admin);
	$app->get('/api/files/{dir}', [API::class, 'getAllFilesByDir'])->add($admin);
	$app->get('/api/files/{dir}/{file_name}', [API::class, 'getFileByName'])->add($admin);
	$app->delete('/api/files/{dir}/{file_name}', [API::class, 'deleteFile'])->add($admin);
	$app->post('/api/files/{dir}/{file_name}/download/{destination_dir}', [API::class, 'downloadFile'])->add($admin);
	#endregion

	#region Companies
	$app->get('/api/companies', [API::class, 'getAllCompanies'])->add($admin);
	$app->post('/api/companies', [API::class, 'addCompany'])->add($admin);
	$app->get('/api/companies/{company_id}', [API::class, 'getCompanyById'])->add($company);
	$app->put('/api/companies/{company_id}', [API::class, 'updateCompany'])->add($admin);
	$app->delete('/api/companies/{company_id}', [API::class, 'deleteCompany'])->add($admin);
	$app->post('/api/companies/{company_id}/restore', [API::class, 'restoreCompany'])->add($admin);
	$app->get('/api/companies/{company_id}/rooms', [API::class, 'getAllRoomsByCompanyId'])->add($company)->add($employer);
	$app->get('/api/companies/{company_id}/teams', [API::class, 'getAllTeamsInCompany'])->add($company)->add($employer);
	$app->get('/api/companies/{company_id}/active-workers', [API::class, 'getActiveWorkersInCompany'])->add($company)->add($employer);
	$app->get('/api/companies/{company_id}/tasks', [API::class, 'getAllTasksByCompany'])->add($company)->add($employer);
	#endregion

	#region Rooms
	$app->get('/api/rooms', [API::class, 'getAllRooms'])->add($admin);
	$app->post('/api/rooms', [API::class, 'addRoom'])->add($company)->add($employer);
	$app->put('/api/rooms/{room_id}', [API::class, 'updateRoom'])->add($company)->add($employer);
	$app->delete('/api/rooms/{room_id}', [API::class, 'deleteRoom'])->add($company)->add($employer);
	$app->get('/api/rooms/{room_id}/has-active-tasks', [API::class, 'checkRoomForActiveTasks'])->add($company)->add($employer);
	$app->get('/api/rooms/{room_id}/items', [API::class, 'getItemsByRoom'])->add($company)->add($employer);
	#endregion

	#region Items
	$app->post('/api/items', [API::class, 'createNewItems'])->add($company)->add($employer);
	$app->put('/api/items/{item_id}', [API::class, 'updateItem'])->add($company)->add($employer);
	$app->delete('/api/items/{item_id}', [API::class, 'deleteItem'])->add($company)->add($employer);
	$app->post('/api/items/{item_id}/scan', [API::class, 'scanItem'])->add($company);
	#endregion

	#region QR codes
	$app->post('/api/qr-codes', [API::class, 'generateQRCode'])->add($company)->add($employer);
	$app->get('/api/qr-codes/scan-check', [API::class, 'checkScannedQRCode'])->add($company);
	#endregion

	#region Teams
	$app->post('/api/teams', [API::class, 'createNewTeam'])->add($company)->add($employer);
	$app->delete('/api/teams/{team_id}', [API::class, 'deleteTeam'])->add($company)->add($employer);
	$app->get('/api/teams/{team_id}/members', [API::class, 'getTeamMembers'])->add($company)->add($employer);
	$app->post('/api/teams/{team_id}/members', [API::class, 'addTeamMembers'])->add($company)->add($employer);
	$app->delete('/api/teams/{team_id}/members/{team_member_id}', [API::class, 'removeTeamMemberFromTeam'])->add($company)->add($employer);
	#endregion

	#region Tasks
	$app->post('/api/tasks', [API::class, 'addTask'])->add($company)->add($employer);
	$app->post('/api/tasks/reminders', [API::class, 'notifyUsersAboutUpcomingTask']);
	$app->get('/api/tasks/{task_id}/status', [API::class, 'taskCurrentStatus'])->add($company);
	$app->post('/api/tasks/{task_id}/end', [API::class, 'endTask'])->add($company);
	$app->post('/api/tasks/{task_id}/archive', [API::class, 'archiveTask'])->add($company)->add($employer);
	$app->get('/api/tasks/{task_id}/report', [API::class, 'generateTaskReport'])->add($company)->add($employer);
	#endregion
};
