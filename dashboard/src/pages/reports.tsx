import React, { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import {
  MagnifyingGlassIcon,
  DocumentArrowDownIcon,
  EyeIcon,
  DocumentTextIcon,
  CalendarIcon,
  UserIcon,
} from '@heroicons/react/24/outline'

interface Report {
  id: string
  sampleId: string
  customerName: string
  reportType: 'microbiome_analysis' | 'diversity_report' | 'pathogen_detection' | 'metabolic_profile'
  status: 'generating' | 'completed' | 'failed'
  generatedAt?: string
  completedAt?: string
  fileUrl?: string
  fileSize?: string
  notes?: string
  summary: {
    totalReads: number
    qualityScore: number
    diversityIndex: number
    keyFindings: string[]
  }
}

const StatusBadge = ({ status }: { status: string }) => {
  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'generating':
        return 'bg-yellow-100 text-yellow-800'
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-secondary-100 text-secondary-800'
    }
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(status)}`}>
      {status}
    </span>
  )
}

const ReportTypeIcon = ({ type }: { type: string }) => {
  return (
    <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-100">
      <DocumentTextIcon className="h-5 w-5 text-primary-600" />
    </div>
  )
}

export default function Reports() {
  const [reports, setReports] = useState<Report[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [typeFilter, setTypeFilter] = useState<string>('all')
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 10

  useEffect(() => {
    // Simulate API call - replace with actual API call
    const fetchReports = async () => {
      try {
        // Mock data for demonstration
        setTimeout(() => {
          setReports([
            {
              id: 'RPT-2024-001',
              sampleId: 'SMP-2024-003',
              customerName: 'Research Institute',
              reportType: 'microbiome_analysis',
              status: 'completed',
              generatedAt: '2024-01-15T12:00:00Z',
              completedAt: '2024-01-15T14:30:00Z',
              fileUrl: '/reports/RPT-2024-001.pdf',
              fileSize: '2.3 MB',
              summary: {
                totalReads: 1250000,
                qualityScore: 92.5,
                diversityIndex: 3.8,
                keyFindings: [
                  'High bacterial diversity detected',
                  'Beneficial Bifidobacterium abundance',
                  'Normal gut microbiome profile'
                ]
              }
            },
            {
              id: 'RPT-2024-002',
              sampleId: 'SMP-2024-001',
              customerName: 'BioTech Solutions',
              reportType: 'diversity_report',
              status: 'generating',
              generatedAt: '2024-01-15T13:45:00Z',
              summary: {
                totalReads: 980000,
                qualityScore: 89.2,
                diversityIndex: 0,
                keyFindings: []
              }
            },
            {
              id: 'RPT-2024-003',
              sampleId: 'SMP-2024-006',
              customerName: 'Academic Research',
              reportType: 'pathogen_detection',
              status: 'completed',
              generatedAt: '2024-01-15T10:15:00Z',
              completedAt: '2024-01-15T11:45:00Z',
              fileUrl: '/reports/RPT-2024-003.pdf',
              fileSize: '1.8 MB',
              summary: {
                totalReads: 750000,
                qualityScore: 94.1,
                diversityIndex: 2.1,
                keyFindings: [
                  'No pathogenic bacteria detected',
                  'Environmental sample profile normal',
                  'Low contamination levels'
                ]
              }
            },
            {
              id: 'RPT-2024-004',
              sampleId: 'SMP-2024-004',
              customerName: 'MicroGen Labs',
              reportType: 'metabolic_profile',
              status: 'generating',
              generatedAt: '2024-01-15T11:30:00Z',
              summary: {
                totalReads: 1100000,
                qualityScore: 91.7,
                diversityIndex: 0,
                keyFindings: []
              }
            },
            {
              id: 'RPT-2024-005',
              sampleId: 'SMP-2024-005',
              customerName: 'Clinical Partners',
              reportType: 'microbiome_analysis',
              status: 'failed',
              generatedAt: '2024-01-14T18:20:00Z',
              notes: 'Report generation failed due to insufficient sequencing data quality',
              summary: {
                totalReads: 45000,
                qualityScore: 62.3,
                diversityIndex: 0,
                keyFindings: []
              }
            },
            {
              id: 'RPT-2024-006',
              sampleId: 'SMP-2024-007',
              customerName: 'Pharma Corp',
              reportType: 'diversity_report',
              status: 'completed',
              generatedAt: '2024-01-14T16:00:00Z',
              completedAt: '2024-01-14T17:30:00Z',
              fileUrl: '/reports/RPT-2024-006.pdf',
              fileSize: '3.1 MB',
              summary: {
                totalReads: 1450000,
                qualityScore: 95.8,
                diversityIndex: 4.2,
                keyFindings: [
                  'Exceptionally high diversity',
                  'Rare species detected',
                  'Comprehensive metabolic pathways'
                ]
              }
            },
          ])
          setLoading(false)
        }, 1000)
      } catch (error) {
        console.error('Failed to fetch reports:', error)
        setLoading(false)
      }
    }

    fetchReports()
  }, [])

  // Filter reports based on search and filters
  const filteredReports = reports.filter(report => {
    const matchesSearch = searchTerm === '' || 
      report.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      report.sampleId.toLowerCase().includes(searchTerm.toLowerCase()) ||
      report.customerName.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesStatus = statusFilter === 'all' || report.status === statusFilter
    const matchesType = typeFilter === 'all' || report.reportType === typeFilter
    
    return matchesSearch && matchesStatus && matchesType
  })

  // Pagination
  const totalPages = Math.ceil(filteredReports.length / itemsPerPage)
  const startIndex = (currentPage - 1) * itemsPerPage
  const endIndex = startIndex + itemsPerPage
  const currentReports = filteredReports.slice(startIndex, endIndex)

  const formatReportType = (type: string) => {
    return type.split('_').map(word => 
      word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ')
  }

  if (loading) {
    return (
      <Layout title="Reports">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      </Layout>
    )
  }

  return (
    <Layout title="Reports">
      <div className="space-y-6">
        {/* Header Actions */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
          <div className="mb-4 sm:mb-0">
            <h2 className="text-2xl font-bold text-secondary-900">Report Management</h2>
            <p className="mt-1 text-sm text-secondary-500">
              View and download generated microbiome analysis reports
            </p>
          </div>
          <div className="flex space-x-3">
            <button className="inline-flex items-center px-4 py-2 border border-secondary-300 rounded-md shadow-sm bg-white text-sm font-medium text-secondary-700 hover:bg-secondary-50">
              <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
              Bulk Export
            </button>
            <button className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm bg-primary-600 text-sm font-medium text-white hover:bg-primary-700">
              <DocumentTextIcon className="h-4 w-4 mr-2" />
              Generate Report
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white p-4 rounded-lg shadow-sm border border-secondary-200">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
            {/* Search */}
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <MagnifyingGlassIcon className="h-5 w-5 text-secondary-400" />
              </div>
              <input
                type="text"
                placeholder="Search reports..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="block w-full pl-10 pr-3 py-2 border border-secondary-300 rounded-md leading-5 bg-white placeholder-secondary-500 focus:outline-none focus:placeholder-secondary-400 focus:ring-1 focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              />
            </div>

            {/* Status Filter */}
            <div>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="block w-full px-3 py-2 border border-secondary-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              >
                <option value="all">All Statuses</option>
                <option value="generating">Generating</option>
                <option value="completed">Completed</option>
                <option value="failed">Failed</option>
              </select>
            </div>

            {/* Type Filter */}
            <div>
              <select
                value={typeFilter}
                onChange={(e) => setTypeFilter(e.target.value)}
                className="block w-full px-3 py-2 border border-secondary-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              >
                <option value="all">All Types</option>
                <option value="microbiome_analysis">Microbiome Analysis</option>
                <option value="diversity_report">Diversity Report</option>
                <option value="pathogen_detection">Pathogen Detection</option>
                <option value="metabolic_profile">Metabolic Profile</option>
              </select>
            </div>

            {/* Clear Filters */}
            <div>
              <button
                onClick={() => {
                  setSearchTerm('')
                  setStatusFilter('all')
                  setTypeFilter('all')
                }}
                className="w-full px-3 py-2 text-sm text-secondary-600 border border-secondary-300 rounded-md hover:bg-secondary-50"
              >
                Clear Filters
              </button>
            </div>
          </div>
        </div>

        {/* Reports Grid */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {currentReports.map((report) => (
            <div key={report.id} className="bg-white rounded-lg shadow-sm border border-secondary-200 p-6">
              <div className="flex items-start justify-between">
                <div className="flex items-center">
                  <ReportTypeIcon type={report.reportType} />
                  <div className="ml-3">
                    <h3 className="text-lg font-medium text-secondary-900">{report.id}</h3>
                    <p className="text-sm text-secondary-500">Sample: {report.sampleId}</p>
                  </div>
                </div>
                <StatusBadge status={report.status} />
              </div>

              <div className="mt-4 space-y-3">
                <div className="flex items-center text-sm text-secondary-600">
                  <UserIcon className="h-4 w-4 mr-2" />
                  {report.customerName}
                </div>
                
                <div className="flex items-center text-sm text-secondary-600">
                  <DocumentTextIcon className="h-4 w-4 mr-2" />
                  {formatReportType(report.reportType)}
                </div>

                {report.generatedAt && (
                  <div className="flex items-center text-sm text-secondary-600">
                    <CalendarIcon className="h-4 w-4 mr-2" />
                    Generated: {new Date(report.generatedAt).toLocaleDateString()}
                  </div>
                )}

                {report.fileSize && (
                  <div className="text-sm text-secondary-600">
                    Size: {report.fileSize}
                  </div>
                )}
              </div>

              {/* Summary Stats */}
              {report.status === 'completed' && (
                <div className="mt-4 p-3 bg-secondary-50 rounded-md">
                  <h4 className="text-sm font-medium text-secondary-900 mb-2">Analysis Summary</h4>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <span className="text-secondary-500">Total Reads:</span>
                      <span className="ml-2 font-medium">{report.summary.totalReads.toLocaleString()}</span>
                    </div>
                    <div>
                      <span className="text-secondary-500">Quality Score:</span>
                      <span className="ml-2 font-medium">{report.summary.qualityScore}%</span>
                    </div>
                    {report.summary.diversityIndex > 0 && (
                      <div className="col-span-2">
                        <span className="text-secondary-500">Diversity Index:</span>
                        <span className="ml-2 font-medium">{report.summary.diversityIndex}</span>
                      </div>
                    )}
                  </div>
                  
                  {report.summary.keyFindings.length > 0 && (
                    <div className="mt-3">
                      <h5 className="text-xs font-medium text-secondary-700 mb-1">Key Findings:</h5>
                      <ul className="text-xs text-secondary-600 space-y-1">
                        {report.summary.keyFindings.map((finding, index) => (
                          <li key={index} className="flex items-start">
                            <span className="inline-block w-1 h-1 bg-primary-600 rounded-full mt-1.5 mr-2 flex-shrink-0"></span>
                            {finding}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              {/* Error Notes */}
              {report.status === 'failed' && report.notes && (
                <div className="mt-4 p-3 bg-red-50 rounded-md">
                  <h4 className="text-sm font-medium text-red-900 mb-1">Error Details</h4>
                  <p className="text-sm text-red-700">{report.notes}</p>
                </div>
              )}

              {/* Actions */}
              <div className="mt-4 flex space-x-3">
                <button className="flex-1 inline-flex items-center justify-center px-3 py-2 border border-secondary-300 rounded-md text-sm font-medium text-secondary-700 bg-white hover:bg-secondary-50">
                  <EyeIcon className="h-4 w-4 mr-2" />
                  View Details
                </button>
                {report.status === 'completed' && report.fileUrl && (
                  <button className="flex-1 inline-flex items-center justify-center px-3 py-2 border border-transparent rounded-md text-sm font-medium text-white bg-primary-600 hover:bg-primary-700">
                    <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
                    Download
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Pagination */}
        <div className="bg-white p-4 rounded-lg shadow-sm border border-secondary-200">
          <div className="flex items-center justify-between">
            <div className="flex items-center text-sm text-secondary-500">
              Showing {startIndex + 1} to {Math.min(endIndex, filteredReports.length)} of {filteredReports.length} reports
            </div>
            <div className="flex space-x-2">
              <button
                onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                disabled={currentPage === 1}
                className="px-3 py-1 text-sm border border-secondary-300 rounded-md bg-white hover:bg-secondary-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Previous
              </button>
              <span className="px-3 py-1 text-sm text-secondary-700">
                Page {currentPage} of {totalPages}
              </span>
              <button
                onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                disabled={currentPage === totalPages}
                className="px-3 py-1 text-sm border border-secondary-300 rounded-md bg-white hover:bg-secondary-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Next
              </button>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}