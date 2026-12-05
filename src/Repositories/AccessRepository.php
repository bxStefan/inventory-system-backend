<?php

namespace Repositories;

use Controllers\DatabaseController as DBController;
use PDO;

/**
 * Lookups for the company check in app/middleware/company.php: which company a record belongs to.
 */
class AccessRepository
{
	/** company_id of each kind of record, keyed by the id name used in routes and request bodies */
	private const COMPANY_OF = [
		'company_id' => 'SELECT company_id FROM companies WHERE company_id = :id',
		'worker_id' => 'SELECT company_id FROM workers WHERE worker_id = :id',
		'room_id' => 'SELECT company_id FROM rooms WHERE room_id = :id',
		'item_id' => 'SELECT R.company_id FROM items I JOIN rooms R ON R.room_id = I.room_id WHERE I.item_id = :id',
		'team_id' => 'SELECT company_id FROM teams WHERE team_id = :id',
		'task_id' => 'SELECT R.company_id FROM tasks T JOIN rooms R ON R.room_id = T.room_id WHERE T.task_id = :id',
	];

	private DBController $database;

	public function __construct(DBController $database)
	{
		$this->database = $database;
	}

	/** @return string[] the id names companiesOf() understands */
	public function keys(): array
	{
		return array_keys(self::COMPANY_OF);
	}

	/**
	 * Resolves the company of every reference over one connection.
	 *
	 * @param array<int, array{0: string, 1: int}> $refs pairs of [id name, id]
	 * @return array<int, int|null> company_id per reference, in the same order; null when the
	 *         record does not exist or has no company
	 */
	public function companiesOf(array $refs): array
	{
		if (!$refs)
			return [];

		$dbConn = $this->database->openConnection();
		$companies = [];
		foreach ($refs as [$key, $id]) {
			$stmt = $dbConn->prepare(self::COMPANY_OF[$key]);
			$stmt->bindValue(':id', $id, PDO::PARAM_INT);
			$stmt->execute();
			$company = $stmt->fetchColumn();
			$companies[] = $company === false || $company === null ? null : (int)$company;
		}
		return $companies;
	}
}
