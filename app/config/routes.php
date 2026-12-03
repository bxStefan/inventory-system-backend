<?php

declare(strict_types=1);

use Slim\App as Slim;
use Controllers\WebAPIController as API;

/*
 * Route conventions:
 * - every path is lowercase, multi-word segments are kebab-case;
 * - resources are plural nouns and the HTTP method carries the action
 *   (GET read, POST create, PUT update, DELETE delete);
 * - ids go in the path, nested under their parent where the relationship is real;
 * - actions that are not plain CRUD are POST to a sub-path named for the action
 *   (/ban, /unban, /restore, /end, /archive, /scan, ...);
 * - authentication actions that work without a JWT live under /api/auth.
 * Auth gating for these paths is configured in app/config/config.php.
 */
return function (Slim $app) {

	#region Main
	$app->get('/', [API::class, 'index']);
	$app->get('/dashboard', [API::class, 'dashboard']);
	$app->get('/generate-docs', [API::class, 'generateDocs']);
	$app->get('/openapi.json', [API::class, 'getOpenApiSpec']); // live spec loaded by Swagger UI
	#endregion

	#region Auth (public)
	$app->post('/api/auth/login', [API::class, 'loginUser']);
	$app->post('/api/auth/admin/login', [API::class, 'loginAdmin']);
	$app->post('/api/auth/register', [API::class, 'registerUser']);
	$app->get('/api/auth/activate/{token}', [API::class, 'activateUserAccount']);
	$app->post('/api/auth/forgot-password', [API::class, 'sendPasswordResetMail']);
	$app->post('/api/auth/reset-password', [API::class, 'resetPassword']);
	$app->put('/api/auth/temp-password', [API::class, 'changeTempPassword']);
	#endregion

	#region Users
	$app->get('/api/users', [API::class, 'getAllUsers']);
	$app->post('/api/users', [API::class, 'createUser']);
	$app->get('/api/users/{worker_id}', [API::class, 'getUserInfo']);
	$app->put('/api/users/{worker_id}', [API::class, 'updateUserByAdmin']);
	$app->put('/api/users/{worker_id}/profile', [API::class, 'updateUserData']);
	$app->put('/api/users/{worker_id}/password', [API::class, 'setNewPassword']);
	$app->post('/api/users/{worker_id}/ban', [API::class, 'banUser']);
	$app->post('/api/users/{worker_id}/unban', [API::class, 'revokeUserAccess']);
	$app->post('/api/users/{worker_id}/pictures', [API::class, 'uploadUserPicture']);
	$app->delete('/api/users/{worker_id}/pictures/{picture_name}', [API::class, 'deleteUserPicture']);
	$app->put('/api/users/{worker_id}/current-task/{task_id}', [API::class, 'enrollUserToTask']);
	$app->delete('/api/users/{worker_id}/current-task', [API::class, 'removeUserFromTask']);
	$app->get('/api/users/{worker_id}/tasks', [API::class, 'getAllTasksForWorker']);
	$app->get('/api/users/{worker_id}/archived-tasks', [API::class, 'getArchivedTasksByUser']);
	#endregion

	#region Logs
	$app->get('/api/logs', [API::class, 'getAllLogs']);
	$app->post('/api/logs/access', [API::class, 'logAccess']);
	#endregion

	#region Files (Firebase storage)
	$app->post('/api/files', [API::class, 'uploadFile']);
	$app->get('/api/files/{dir}', [API::class, 'getAllFilesByDir']);
	$app->get('/api/files/{dir}/{file_name}', [API::class, 'getFileByName']);
	$app->delete('/api/files/{dir}/{file_name}', [API::class, 'deleteFile']);
	$app->post('/api/files/{dir}/{file_name}/download/{destination_dir}', [API::class, 'downloadFile']);
	#endregion

	#region Companies
	$app->get('/api/companies', [API::class, 'getAllCompanies']);
	$app->post('/api/companies', [API::class, 'addCompany']);
	$app->get('/api/companies/{company_id}', [API::class, 'getCompanyById']);
	$app->put('/api/companies/{company_id}', [API::class, 'updateCompany']);
	$app->delete('/api/companies/{company_id}', [API::class, 'deleteCompany']);
	$app->post('/api/companies/{company_id}/restore', [API::class, 'restoreCompany']);
	$app->get('/api/companies/{company_id}/rooms', [API::class, 'getAllRoomsByCompanyId']);
	$app->get('/api/companies/{company_id}/teams', [API::class, 'getAllTeamsInCompany']);
	$app->get('/api/companies/{company_id}/active-workers', [API::class, 'getActiveWorkersInCompany']);
	$app->get('/api/companies/{company_id}/tasks', [API::class, 'getAllTasksByCompany']);
	#endregion

	#region Rooms
	$app->get('/api/rooms', [API::class, 'getAllRooms']);
	$app->post('/api/rooms', [API::class, 'addRoom']);
	$app->put('/api/rooms/{room_id}', [API::class, 'updateRoom']);
	$app->delete('/api/rooms/{room_id}', [API::class, 'deleteRoom']);
	$app->get('/api/rooms/{room_id}/has-active-tasks', [API::class, 'checkRoomForActiveTasks']);
	$app->get('/api/rooms/{room_id}/items', [API::class, 'getItemsByRoom']);
	#endregion

	#region Items
	$app->post('/api/items', [API::class, 'createNewItems']);
	$app->put('/api/items/{item_id}', [API::class, 'updateItem']);
	$app->delete('/api/items/{item_id}', [API::class, 'deleteItem']);
	$app->post('/api/items/{item_id}/scan', [API::class, 'scanItem']);
	#endregion

	#region QR codes
	$app->post('/api/qr-codes', [API::class, 'generateQRCode']);
	$app->get('/api/qr-codes/scan-check', [API::class, 'checkScannedQRCode']);
	#endregion

	#region Teams
	$app->post('/api/teams', [API::class, 'createNewTeam']);
	$app->delete('/api/teams/{team_id}', [API::class, 'deleteTeam']);
	$app->get('/api/teams/{team_id}/members', [API::class, 'getTeamMembers']);
	$app->post('/api/teams/{team_id}/members', [API::class, 'addTeamMembers']);
	$app->delete('/api/teams/{team_id}/members/{team_member_id}', [API::class, 'removeTeamMemberFromTeam']);
	#endregion

	#region Tasks
	$app->post('/api/tasks', [API::class, 'addTask']);
	$app->post('/api/tasks/reminders', [API::class, 'notifyUsersAboutUpcomingTask']);
	$app->get('/api/tasks/{task_id}/status', [API::class, 'taskCurrentStatus']);
	$app->post('/api/tasks/{task_id}/end', [API::class, 'endTask']);
	$app->post('/api/tasks/{task_id}/archive', [API::class, 'archiveTask']);
	$app->get('/api/tasks/{task_id}/report', [API::class, 'generateTaskReport']);
	#endregion
};
